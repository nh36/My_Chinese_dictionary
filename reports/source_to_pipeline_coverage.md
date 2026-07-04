# Source-to-pipeline coverage audit

> This report is source-anchored: every row comes from the corrected Schuessler
> numeric source inventory (`parse_schuessler_headers(..., apply_overrides=True)`).

## Summary

- Total corrected Schuessler source IDs: 1305
- IDs absent from integrated model: 381
- IDs rendered in generated curated TeX: 1145
- IDs represented in current `main.tex`: 120

### Done-criteria framing

- **A. Source inventory complete**: every Schuessler source ID exists and is classified.
- **B. Pipeline coverage complete**: every source ID has integrated/pipeline status.
- **C. Render coverage complete**: every source ID intended for display is rendered.
- **D. Editorial completion**: rendered/generated entries are reviewed and accepted.

Current report supports A and measures progress toward B/C; it does not claim D.

## Count by pipeline status

| Pipeline status | Count |
| --- | ---: |
| `cross_reference_only_unrendered` | 3 |
| `generated_missing_series` | 804 |
| `hand_only` | 104 |
| `hand_with_generated_addenda` | 16 |
| `no_k_source_id_unrendered` | 29 |
| `source_only_no_packet` | 24 |
| `stale_or_inconsistent_report_state` | 325 |

## Count by rhyme section

| Section | Corrected source IDs | In integrated model | Rendered in generated TeX | In current `main.tex` | In curation JSON |
| ---: | ---: | ---: | ---: | ---: | ---: |
| 01 | 73 | 72 | 15 | 65 | 15 |
| 02 | 40 | 40 | 38 | 2 | 38 |
| 03 | 69 | 67 | 67 | 0 | 67 |
| 04 | 66 | 64 | 63 | 1 | 63 |
| 05 | 39 | 38 | 38 | 0 | 38 |
| 06 | 24 | 22 | 22 | 0 | 22 |
| 07 | 34 | 29 | 29 | 0 | 29 |
| 08 | 24 | 21 | 21 | 0 | 21 |
| 09 | 33 | 33 | 33 | 0 | 33 |
| 10 | 41 | 40 | 18 | 22 | 18 |
| 11 | 24 | 20 | 20 | 0 | 20 |
| 12 | 27 | 24 | 24 | 0 | 24 |
| 13 | 78 | 74 | 73 | 1 | 73 |
| 14 | 25 | 24 | 24 | 0 | 24 |
| 15 | 15 | 15 | 15 | 0 | 15 |
| 16 | 45 | 42 | 42 | 0 | 42 |
| 17 | 16 | 14 | 14 | 0 | 14 |
| 18 | 19 | 18 | 7 | 13 | 7 |
| 19 | 23 | 22 | 12 | 16 | 12 |
| 20 | 19 | 19 | 19 | 0 | 19 |
| 21 | 38 | 37 | 37 | 0 | 37 |
| 22 | 19 | 18 | 18 | 0 | 18 |
| 23 | 32 | 24 | 31 | 0 | 31 |
| 24 | 58 | 19 | 56 | 0 | 56 |
| 25 | 44 | 14 | 43 | 0 | 43 |
| 26 | 39 | 14 | 39 | 0 | 39 |
| 27 | 20 | 4 | 20 | 0 | 20 |
| 28 | 20 | 5 | 20 | 0 | 20 |
| 29 | 44 | 11 | 42 | 0 | 42 |
| 30 | 22 | 5 | 21 | 0 | 21 |
| 31 | 24 | 5 | 23 | 0 | 23 |
| 32 | 40 | 14 | 40 | 0 | 40 |
| 33 | 36 | 11 | 34 | 0 | 34 |
| 34 | 32 | 15 | 32 | 0 | 32 |
| 35 | 21 | 4 | 19 | 0 | 19 |
| 36 | 28 | 10 | 24 | 0 | 24 |
| 37 | 22 | 6 | 21 | 0 | 21 |
| 38 | 32 | 10 | 31 | 0 | 31 |

## Section 01 detailed table

| GSC ID | K tokens | Source page | Cross-ref only | Main | Pilot | Curation | Rendered | Integrated mode | Pipeline status |
| --- | --- | ---: | --- | --- | --- | --- | --- | --- | --- |
| `01-01` | `49; 1258a` | 71 | no | yes | yes | yes | yes | `hand_with_generated_additions` | `hand_with_generated_addenda` |
| `01-02` | `50` | 72 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-03` | `51` | 72 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-04` | `52` | 72 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-05` | `56` | 72 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-06` | `53; 91` | 72 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-07` | `54` | 72 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-08` | `642a; 642b; 642c; 642d; 642e; 642f; 642g` | 72 | yes | no | no | no | no | `—` | `cross_reference_only_unrendered` |
| `01-09` | `803` | 72 | no | no | no | yes | yes | `generated_missing_series` | `generated_missing_series` |
| `01-10` | `74` | 73 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-11` | `32` | 73 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-12` | `33` | 73 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-13` | `34` | 73 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-14` | `35` | 73 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-15` | `36` | 73 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-16` | `38` | 74 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-17` | `55` | 74 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-18` | `57; 78; 85` | 74 | no | yes | yes | yes | yes | `hand_with_generated_additions` | `hand_with_generated_addenda` |
| `01-19` | `95` | 74 | no | yes | yes | yes | yes | `hand_with_generated_additions` | `hand_with_generated_addenda` |
| `01-20` | `96` | 74 | no | no | no | yes | yes | `generated_missing_series` | `generated_missing_series` |
| `01-21` | `41` | 75 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-22` | `42` | 75 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-23` | `97; 43` | 75 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-24` | `98` | 75 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-25` | `99` | 76 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-26` | `100` | 76 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-27` | `44` | 76 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-28` | `61` | 76 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-29` | `58` | 76 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-30` | `60` | 77 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-31` | `79; 67` | 77 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-32` | `81` | 77 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-33` | `80` | 77 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-34` | `37` | 77 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-35` | `59` | 77 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-36` | `62` | 78 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-37` | `64` | 78 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-38` | `45` | 78 | no | yes | yes | yes | yes | `hand_with_generated_additions` | `hand_with_generated_addenda` |
| `01-39` | `84` | 79 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-40` | `1242b` | 79 | no | no | no | yes | yes | `generated_missing_series` | `generated_missing_series` |
| `01-41` | `86` | 79 | no | no | no | yes | yes | `generated_missing_series` | `generated_missing_series` |
| `01-42` | `82` | 79 | no | yes | yes | yes | yes | `hand_with_generated_additions` | `hand_with_generated_addenda` |
| `01-43` | `83` | 80 | no | yes | yes | yes | yes | `hand_with_generated_additions` | `hand_with_generated_addenda` |
| `01-44` | `83n` | 80 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-45` | `89; 75` | 80 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-46` | `63` | 81 | no | no | no | yes | yes | `generated_missing_series` | `generated_missing_series` |
| `01-47` | `47` | 81 | no | no | no | yes | yes | `generated_missing_series` | `generated_missing_series` |
| `01-48` | `48` | 81 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-49` | `92` | 81 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-50` | `93` | 81 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-51` | `69` | 81 | no | no | no | yes | yes | `generated_missing_series` | `generated_missing_series` |
| `01-52` | `70` | 82 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-53` | `71` | 82 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-54` | `76` | 82 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-55` | `—` | 82 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-56` | `94` | 82 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-57` | `46` | 83 | no | yes | yes | yes | yes | `hand_with_generated_additions` | `hand_with_generated_addenda` |
| `01-58` | `65` | 84 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-59` | `66` | 84 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-60` | `87` | 84 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-61` | `68` | 84 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-62` | `90; 88` | 84 | no | yes | yes | yes | yes | `hand_with_generated_additions` | `hand_with_generated_addenda` |
| `01-63` | `91` | 84 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-64` | `72` | 85 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-65` | `73` | 85 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-66` | `101` | 85 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-67` | `102; 771` | 85 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-68` | `39` | 86 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-69` | `103` | 87 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-70` | `106` | 87 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-71` | `104` | 87 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-72` | `105` | 87 | no | yes | yes | no | no | `hand_only` | `hand_only` |
| `01-73` | `40` | 88 | no | yes | yes | no | no | `hand_only` | `hand_only` |

## IDs present in corrected source but absent from integrated model (381)

| Section | Count | IDs |
| ---: | ---: | --- |
| 01 | 1 | `01-08` |
| 03 | 2 | `03-51`, `03-53` |
| 04 | 2 | `04-46`, `04-60` |
| 05 | 1 | `05-22` |
| 06 | 2 | `06-07`, `06-08` |
| 07 | 5 | `07-01`, `07-17`, `07-30`, `07-32`, `07-34` |
| 08 | 3 | `08-06`, `08-20`, `08-23` |
| 10 | 1 | `10-41` |
| 11 | 4 | `11-01`, `11-02`, `11-03`, `11-04` |
| 12 | 3 | `12-04`, `12-06`, `12-17` |
| 13 | 4 | `13-28`, `13-29`, `13-49`, `13-63` |
| 14 | 1 | `14-01` |
| 16 | 3 | `16-04`, `16-05`, `16-25` |
| 17 | 2 | `17-04`, `17-10` |
| 18 | 1 | `18-14` |
| 19 | 1 | `19-20` |
| 21 | 1 | `21-32` |
| 22 | 1 | `22-15` |
| 23 | 8 | `23-24`, `23-25`, `23-26`, `23-28`, `23-29`, `23-30`, `23-31`, `23-32` |
| 24 | 39 | `24-03`, `24-04`, `24-06`, `24-07`, `24-09`, `24-10`, `24-13`, `24-14`, `24-15`, `24-16`, `24-18`, `24-19`, `24-20`, `24-24`, `24-25`, `24-26`, `24-27`, `24-28`, `24-29`, `24-31`, `24-32`, `24-33`, `24-34`, `24-36`, `24-37`, `24-38`, `24-40`, `24-42`, `24-43`, `24-44`, `24-45`, `24-46`, `24-48`, `24-50`, `24-51`, `24-52`, `24-53`, `24-55`, `24-57` |
| 25 | 30 | `25-03`, `25-04`, `25-05`, `25-06`, `25-07`, `25-08`, `25-09`, `25-10`, `25-13`, `25-16`, `25-18`, `25-21`, `25-22`, `25-23`, `25-26`, `25-27`, `25-29`, `25-30`, `25-32`, `25-33`, `25-34`, `25-35`, `25-36`, `25-37`, `25-39`, `25-40`, `25-41`, `25-42`, `25-43`, `25-44` |
| 26 | 25 | `26-01`, `26-02`, `26-03`, `26-04`, `26-07`, `26-08`, `26-10`, `26-11`, `26-12`, `26-13`, `26-16`, `26-18`, `26-20`, `26-21`, `26-22`, `26-23`, `26-26`, `26-30`, `26-31`, `26-32`, `26-33`, `26-34`, `26-35`, `26-36`, `26-37` |
| 27 | 16 | `27-01`, `27-03`, `27-05`, `27-07`, `27-09`, `27-10`, `27-11`, `27-12`, `27-13`, `27-14`, `27-15`, `27-16`, `27-17`, `27-18`, `27-19`, `27-20` |
| 28 | 15 | `28-02`, `28-03`, `28-06`, `28-07`, `28-08`, `28-09`, `28-10`, `28-12`, `28-13`, `28-14`, `28-16`, `28-17`, `28-18`, `28-19`, `28-20` |
| 29 | 33 | `29-02`, `29-03`, `29-04`, `29-05`, `29-06`, `29-07`, `29-10`, `29-12`, `29-14`, `29-16`, `29-18`, `29-19`, `29-20`, `29-21`, `29-22`, `29-23`, `29-24`, `29-25`, `29-27`, `29-28`, `29-29`, `29-30`, `29-31`, `29-32`, `29-34`, `29-35`, `29-36`, `29-37`, `29-38`, `29-39`, `29-40`, `29-43`, `29-44` |
| 30 | 17 | `30-03`, `30-04`, `30-05`, `30-06`, `30-07`, `30-08`, `30-09`, `30-10`, `30-12`, `30-13`, `30-15`, `30-16`, `30-17`, `30-18`, `30-19`, `30-20`, `30-22` |
| 31 | 19 | `31-01`, `31-03`, `31-04`, `31-05`, `31-06`, `31-07`, `31-08`, `31-10`, `31-11`, `31-12`, `31-13`, `31-14`, `31-15`, `31-18`, `31-19`, `31-21`, `31-22`, `31-23`, `31-24` |
| 32 | 26 | `32-02`, `32-03`, `32-04`, `32-06`, `32-11`, `32-12`, `32-13`, `32-14`, `32-15`, `32-17`, `32-18`, `32-19`, `32-20`, `32-21`, `32-23`, `32-24`, `32-25`, `32-27`, `32-28`, `32-29`, `32-30`, `32-34`, `32-35`, `32-36`, `32-37`, `32-39` |
| 33 | 25 | `33-03`, `33-04`, `33-06`, `33-07`, `33-08`, `33-09`, `33-10`, `33-11`, `33-12`, `33-14`, `33-16`, `33-17`, `33-18`, `33-19`, `33-21`, `33-22`, `33-23`, `33-24`, `33-26`, `33-27`, `33-28`, `33-31`, `33-32`, `33-33`, `33-34` |
| 34 | 17 | `34-02`, `34-03`, `34-04`, `34-05`, `34-06`, `34-07`, `34-08`, `34-09`, `34-10`, `34-19`, `34-22`, `34-25`, `34-27`, `34-28`, `34-29`, `34-31`, `34-32` |
| 35 | 17 | `35-01`, `35-02`, `35-04`, `35-05`, `35-06`, `35-07`, `35-08`, `35-09`, `35-11`, `35-13`, `35-14`, `35-15`, `35-16`, `35-17`, `35-18`, `35-19`, `35-20` |
| 36 | 18 | `36-02`, `36-03`, `36-04`, `36-08`, `36-09`, `36-10`, `36-13`, `36-15`, `36-16`, `36-17`, `36-19`, `36-20`, `36-21`, `36-23`, `36-24`, `36-25`, `36-27`, `36-28` |
| 37 | 16 | `37-03`, `37-04`, `37-05`, `37-06`, `37-07`, `37-09`, `37-10`, `37-11`, `37-12`, `37-13`, `37-14`, `37-17`, `37-18`, `37-20`, `37-21`, `37-22` |
| 38 | 22 | `38-01`, `38-02`, `38-06`, `38-08`, `38-09`, `38-10`, `38-12`, `38-13`, `38-15`, `38-17`, `38-19`, `38-20`, `38-21`, `38-22`, `38-23`, `38-24`, `38-26`, `38-27`, `38-29`, `38-30`, `38-31`, `38-32` |

## IDs present in main.tex but not in generated curation (104)

| Section | Count | IDs |
| ---: | ---: | --- |
| 01 | 57 | `01-02`, `01-03`, `01-04`, `01-05`, `01-06`, `01-07`, `01-10`, `01-11`, `01-12`, `01-13`, `01-14`, `01-15`, `01-16`, `01-17`, `01-21`, `01-22`, `01-23`, `01-24`, `01-25`, `01-26`, `01-27`, `01-28`, `01-29`, `01-30`, `01-31`, `01-32`, `01-33`, `01-34`, `01-35`, `01-36`, `01-37`, `01-39`, `01-44`, `01-45`, `01-48`, `01-49`, `01-50`, `01-52`, `01-53`, `01-54`, `01-55`, `01-56`, `01-58`, `01-59`, `01-60`, `01-61`, `01-63`, `01-64`, `01-65`, `01-66`, `01-67`, `01-68`, `01-69`, `01-70`, `01-71`, `01-72`, `01-73` |
| 02 | 2 | `02-07`, `02-30` |
| 04 | 1 | `04-64` |
| 10 | 22 | `10-01`, `10-02`, `10-03`, `10-04`, `10-05`, `10-06`, `10-07`, `10-08`, `10-09`, `10-10`, `10-11`, `10-12`, `10-13`, `10-16`, `10-18`, `10-19`, `10-22`, `10-23`, `10-24`, `10-27`, `10-29`, `10-33` |
| 13 | 1 | `13-26` |
| 18 | 11 | `18-01`, `18-03`, `18-04`, `18-05`, `18-06`, `18-07`, `18-08`, `18-11`, `18-13`, `18-15`, `18-16` |
| 19 | 10 | `19-05`, `19-07`, `19-08`, `19-11`, `19-12`, `19-13`, `19-14`, `19-15`, `19-16`, `19-17` |

## IDs present in generated curation but not in main.tex (1129)

| Section | Count | IDs |
| ---: | ---: | --- |
| 01 | 7 | `01-09`, `01-20`, `01-40`, `01-41`, `01-46`, `01-47`, `01-51` |
| 02 | 38 | `02-01`, `02-02`, `02-03`, `02-04`, `02-05`, `02-06`, `02-08`, `02-09`, `02-10`, `02-11`, `02-12`, `02-13`, `02-14`, `02-15`, `02-16`, `02-17`, `02-18`, `02-19`, `02-20`, `02-21`, `02-22`, `02-23`, `02-24`, `02-25`, `02-26`, `02-27`, `02-28`, `02-29`, `02-31`, `02-32`, `02-33`, `02-34`, `02-35`, `02-36`, `02-37`, `02-38`, `02-39`, `02-40` |
| 03 | 67 | `03-01`, `03-02`, `03-03`, `03-04`, `03-05`, `03-06`, `03-07`, `03-08`, `03-09`, `03-10`, `03-11`, `03-12`, `03-13`, `03-14`, `03-15`, `03-16`, `03-17`, `03-18`, `03-19`, `03-20`, `03-21`, `03-22`, `03-23`, `03-24`, `03-25`, `03-26`, `03-27`, `03-28`, `03-29`, `03-30`, `03-31`, `03-32`, `03-33`, `03-34`, `03-35`, `03-36`, `03-37`, `03-38`, `03-39`, `03-40`, `03-41`, `03-42`, `03-43`, `03-44`, `03-45`, `03-46`, `03-47`, `03-48`, `03-49`, `03-50`, `03-52`, `03-54`, `03-55`, `03-56`, `03-57`, `03-58`, `03-59`, `03-60`, `03-61`, `03-62`, `03-63`, `03-64`, `03-65`, `03-66`, `03-67`, `03-68`, `03-69` |
| 04 | 63 | `04-01`, `04-02`, `04-03`, `04-04`, `04-05`, `04-06`, `04-07`, `04-08`, `04-09`, `04-10`, `04-11`, `04-12`, `04-13`, `04-14`, `04-15`, `04-16`, `04-17`, `04-18`, `04-19`, `04-20`, `04-21`, `04-22`, `04-23`, `04-24`, `04-25`, `04-26`, `04-27`, `04-28`, `04-29`, `04-30`, `04-31`, `04-32`, `04-33`, `04-34`, `04-35`, `04-36`, `04-37`, `04-38`, `04-39`, `04-40`, `04-41`, `04-42`, `04-43`, `04-44`, `04-45`, `04-47`, `04-48`, `04-49`, `04-50`, `04-51`, `04-52`, `04-53`, `04-54`, `04-55`, `04-56`, `04-57`, `04-58`, `04-59`, `04-61`, `04-62`, `04-63`, `04-65`, `04-66` |
| 05 | 38 | `05-01`, `05-02`, `05-03`, `05-04`, `05-05`, `05-06`, `05-07`, `05-08`, `05-09`, `05-10`, `05-11`, `05-12`, `05-13`, `05-14`, `05-15`, `05-16`, `05-17`, `05-18`, `05-19`, `05-20`, `05-21`, `05-23`, `05-24`, `05-25`, `05-26`, `05-27`, `05-28`, `05-29`, `05-30`, `05-31`, `05-32`, `05-33`, `05-34`, `05-35`, `05-36`, `05-37`, `05-38`, `05-39` |
| 06 | 22 | `06-01`, `06-02`, `06-03`, `06-04`, `06-05`, `06-06`, `06-09`, `06-10`, `06-11`, `06-12`, `06-13`, `06-14`, `06-15`, `06-16`, `06-17`, `06-18`, `06-19`, `06-20`, `06-21`, `06-22`, `06-23`, `06-24` |
| 07 | 29 | `07-02`, `07-03`, `07-04`, `07-05`, `07-06`, `07-07`, `07-08`, `07-09`, `07-10`, `07-11`, `07-12`, `07-13`, `07-14`, `07-15`, `07-16`, `07-18`, `07-19`, `07-20`, `07-21`, `07-22`, `07-23`, `07-24`, `07-25`, `07-26`, `07-27`, `07-28`, `07-29`, `07-31`, `07-33` |
| 08 | 21 | `08-01`, `08-02`, `08-03`, `08-04`, `08-05`, `08-07`, `08-08`, `08-09`, `08-10`, `08-11`, `08-12`, `08-13`, `08-14`, `08-15`, `08-16`, `08-17`, `08-18`, `08-19`, `08-21`, `08-22`, `08-24` |
| 09 | 33 | `09-01`, `09-02`, `09-03`, `09-04`, `09-05`, `09-06`, `09-07`, `09-08`, `09-09`, `09-10`, `09-11`, `09-12`, `09-13`, `09-14`, `09-15`, `09-16`, `09-17`, `09-18`, `09-19`, `09-20`, `09-21`, `09-22`, `09-23`, `09-24`, `09-25`, `09-26`, `09-27`, `09-28`, `09-29`, `09-30`, `09-31`, `09-32`, `09-33` |
| 10 | 18 | `10-14`, `10-15`, `10-17`, `10-20`, `10-21`, `10-25`, `10-26`, `10-28`, `10-30`, `10-31`, `10-32`, `10-34`, `10-35`, `10-36`, `10-37`, `10-38`, `10-39`, `10-40` |
| 11 | 20 | `11-05`, `11-06`, `11-07`, `11-08`, `11-09`, `11-10`, `11-11`, `11-12`, `11-13`, `11-14`, `11-15`, `11-16`, `11-17`, `11-18`, `11-19`, `11-20`, `11-21`, `11-22`, `11-23`, `11-24` |
| 12 | 24 | `12-01`, `12-02`, `12-03`, `12-05`, `12-07`, `12-08`, `12-09`, `12-10`, `12-11`, `12-12`, `12-13`, `12-14`, `12-15`, `12-16`, `12-18`, `12-19`, `12-20`, `12-21`, `12-22`, `12-23`, `12-24`, `12-25`, `12-26`, `12-27` |
| 13 | 73 | `13-01`, `13-02`, `13-03`, `13-04`, `13-05`, `13-06`, `13-07`, `13-08`, `13-09`, `13-10`, `13-11`, `13-12`, `13-13`, `13-14`, `13-15`, `13-16`, `13-17`, `13-18`, `13-19`, `13-20`, `13-21`, `13-22`, `13-23`, `13-24`, `13-25`, `13-27`, `13-30`, `13-31`, `13-32`, `13-33`, `13-34`, `13-35`, `13-36`, `13-37`, `13-38`, `13-39`, `13-40`, `13-41`, `13-42`, `13-43`, `13-44`, `13-45`, `13-46`, `13-47`, `13-48`, `13-50`, `13-51`, `13-52`, `13-53`, `13-54`, `13-55`, `13-56`, `13-57`, `13-58`, `13-59`, `13-60`, `13-61`, `13-62`, `13-64`, `13-65`, `13-66`, `13-67`, `13-68`, `13-69`, `13-70`, `13-71`, `13-72`, `13-73`, `13-74`, `13-75`, `13-76`, `13-77`, `13-78` |
| 14 | 24 | `14-02`, `14-03`, `14-04`, `14-05`, `14-06`, `14-07`, `14-08`, `14-09`, `14-10`, `14-11`, `14-12`, `14-13`, `14-14`, `14-15`, `14-16`, `14-17`, `14-18`, `14-19`, `14-20`, `14-21`, `14-22`, `14-23`, `14-24`, `14-25` |
| 15 | 15 | `15-01`, `15-02`, `15-03`, `15-04`, `15-05`, `15-06`, `15-07`, `15-08`, `15-09`, `15-10`, `15-11`, `15-12`, `15-13`, `15-14`, `15-15` |
| 16 | 42 | `16-01`, `16-02`, `16-03`, `16-06`, `16-07`, `16-08`, `16-09`, `16-10`, `16-11`, `16-12`, `16-13`, `16-14`, `16-15`, `16-16`, `16-17`, `16-18`, `16-19`, `16-20`, `16-21`, `16-22`, `16-23`, `16-24`, `16-26`, `16-27`, `16-28`, `16-29`, `16-30`, `16-31`, `16-32`, `16-33`, `16-34`, `16-35`, `16-36`, `16-37`, `16-38`, `16-39`, `16-40`, `16-41`, `16-42`, `16-43`, `16-44`, `16-45` |
| 17 | 14 | `17-01`, `17-02`, `17-03`, `17-05`, `17-06`, `17-07`, `17-08`, `17-09`, `17-11`, `17-12`, `17-13`, `17-14`, `17-15`, `17-16` |
| 18 | 5 | `18-02`, `18-10`, `18-12`, `18-17`, `18-19` |
| 19 | 6 | `19-02`, `19-03`, `19-09`, `19-10`, `19-19`, `19-23` |
| 20 | 19 | `20-01`, `20-02`, `20-03`, `20-04`, `20-05`, `20-06`, `20-07`, `20-08`, `20-09`, `20-10`, `20-11`, `20-12`, `20-13`, `20-14`, `20-15`, `20-16`, `20-17`, `20-18`, `20-19` |
| 21 | 37 | `21-01`, `21-02`, `21-03`, `21-04`, `21-05`, `21-06`, `21-07`, `21-08`, `21-09`, `21-10`, `21-11`, `21-12`, `21-13`, `21-14`, `21-15`, `21-16`, `21-17`, `21-18`, `21-19`, `21-20`, `21-21`, `21-22`, `21-23`, `21-24`, `21-25`, `21-26`, `21-27`, `21-28`, `21-29`, `21-30`, `21-31`, `21-33`, `21-34`, `21-35`, `21-36`, `21-37`, `21-38` |
| 22 | 18 | `22-01`, `22-02`, `22-03`, `22-04`, `22-05`, `22-06`, `22-07`, `22-08`, `22-09`, `22-10`, `22-11`, `22-12`, `22-13`, `22-14`, `22-16`, `22-17`, `22-18`, `22-19` |
| 23 | 31 | `23-01`, `23-02`, `23-03`, `23-04`, `23-05`, `23-06`, `23-07`, `23-08`, `23-09`, `23-10`, `23-11`, `23-12`, `23-13`, `23-14`, `23-15`, `23-16`, `23-17`, `23-18`, `23-19`, `23-20`, `23-21`, `23-22`, `23-23`, `23-24`, `23-25`, `23-26`, `23-27`, `23-28`, `23-29`, `23-31`, `23-32` |
| 24 | 56 | `24-01`, `24-02`, `24-03`, `24-05`, `24-07`, `24-08`, `24-09`, `24-10`, `24-11`, `24-12`, `24-13`, `24-14`, `24-15`, `24-16`, `24-17`, `24-18`, `24-19`, `24-20`, `24-21`, `24-22`, `24-23`, `24-24`, `24-25`, `24-26`, `24-27`, `24-28`, `24-29`, `24-30`, `24-31`, `24-32`, `24-33`, `24-34`, `24-35`, `24-36`, `24-37`, `24-38`, `24-39`, `24-40`, `24-41`, `24-42`, `24-43`, `24-44`, `24-45`, `24-46`, `24-47`, `24-48`, `24-49`, `24-50`, `24-51`, `24-52`, `24-53`, `24-54`, `24-55`, `24-56`, `24-57`, `24-58` |
| 25 | 43 | `25-01`, `25-02`, `25-03`, `25-05`, `25-06`, `25-07`, `25-08`, `25-09`, `25-10`, `25-11`, `25-12`, `25-13`, `25-14`, `25-15`, `25-16`, `25-17`, `25-18`, `25-19`, `25-20`, `25-21`, `25-22`, `25-23`, `25-24`, `25-25`, `25-26`, `25-27`, `25-28`, `25-29`, `25-30`, `25-31`, `25-32`, `25-33`, `25-34`, `25-35`, `25-36`, `25-37`, `25-38`, `25-39`, `25-40`, `25-41`, `25-42`, `25-43`, `25-44` |
| 26 | 39 | `26-01`, `26-02`, `26-03`, `26-04`, `26-05`, `26-06`, `26-07`, `26-08`, `26-09`, `26-10`, `26-11`, `26-12`, `26-13`, `26-14`, `26-15`, `26-16`, `26-17`, `26-18`, `26-19`, `26-20`, `26-21`, `26-22`, `26-23`, `26-24`, `26-25`, `26-26`, `26-27`, `26-28`, `26-29`, `26-30`, `26-31`, `26-32`, `26-33`, `26-34`, `26-35`, `26-36`, `26-37`, `26-38`, `26-39` |
| 27 | 20 | `27-01`, `27-02`, `27-03`, `27-04`, `27-05`, `27-06`, `27-07`, `27-08`, `27-09`, `27-10`, `27-11`, `27-12`, `27-13`, `27-14`, `27-15`, `27-16`, `27-17`, `27-18`, `27-19`, `27-20` |
| 28 | 20 | `28-01`, `28-02`, `28-03`, `28-04`, `28-05`, `28-06`, `28-07`, `28-08`, `28-09`, `28-10`, `28-11`, `28-12`, `28-13`, `28-14`, `28-15`, `28-16`, `28-17`, `28-18`, `28-19`, `28-20` |
| 29 | 42 | `29-01`, `29-02`, `29-03`, `29-04`, `29-06`, `29-07`, `29-08`, `29-09`, `29-10`, `29-11`, `29-12`, `29-13`, `29-14`, `29-15`, `29-16`, `29-17`, `29-18`, `29-19`, `29-20`, `29-21`, `29-22`, `29-23`, `29-24`, `29-25`, `29-26`, `29-27`, `29-28`, `29-29`, `29-30`, `29-31`, `29-32`, `29-33`, `29-34`, `29-35`, `29-36`, `29-37`, `29-38`, `29-39`, `29-41`, `29-42`, `29-43`, `29-44` |
| 30 | 21 | `30-01`, `30-02`, `30-03`, `30-04`, `30-05`, `30-06`, `30-07`, `30-08`, `30-09`, `30-10`, `30-11`, `30-12`, `30-13`, `30-14`, `30-16`, `30-17`, `30-18`, `30-19`, `30-20`, `30-21`, `30-22` |
| 31 | 23 | `31-01`, `31-02`, `31-03`, `31-04`, `31-05`, `31-06`, `31-07`, `31-08`, `31-09`, `31-10`, `31-11`, `31-12`, `31-14`, `31-15`, `31-16`, `31-17`, `31-18`, `31-19`, `31-20`, `31-21`, `31-22`, `31-23`, `31-24` |
| 32 | 40 | `32-01`, `32-02`, `32-03`, `32-04`, `32-05`, `32-06`, `32-07`, `32-08`, `32-09`, `32-10`, `32-11`, `32-12`, `32-13`, `32-14`, `32-15`, `32-16`, `32-17`, `32-18`, `32-19`, `32-20`, `32-21`, `32-22`, `32-23`, `32-24`, `32-25`, `32-26`, `32-27`, `32-28`, `32-29`, `32-30`, `32-31`, `32-32`, `32-33`, `32-34`, `32-35`, `32-36`, `32-37`, `32-38`, `32-39`, `32-40` |
| 33 | 34 | `33-01`, `33-02`, `33-03`, `33-04`, `33-05`, `33-06`, `33-07`, `33-08`, `33-09`, `33-10`, `33-11`, `33-12`, `33-13`, `33-14`, `33-15`, `33-16`, `33-17`, `33-18`, `33-19`, `33-20`, `33-22`, `33-23`, `33-24`, `33-25`, `33-26`, `33-27`, `33-28`, `33-29`, `33-30`, `33-32`, `33-33`, `33-34`, `33-35`, `33-36` |
| 34 | 32 | `34-01`, `34-02`, `34-03`, `34-04`, `34-05`, `34-06`, `34-07`, `34-08`, `34-09`, `34-10`, `34-11`, `34-12`, `34-13`, `34-14`, `34-15`, `34-16`, `34-17`, `34-18`, `34-19`, `34-20`, `34-21`, `34-22`, `34-23`, `34-24`, `34-25`, `34-26`, `34-27`, `34-28`, `34-29`, `34-30`, `34-31`, `34-32` |
| 35 | 19 | `35-02`, `35-03`, `35-04`, `35-05`, `35-06`, `35-07`, `35-09`, `35-10`, `35-11`, `35-12`, `35-13`, `35-14`, `35-15`, `35-16`, `35-17`, `35-18`, `35-19`, `35-20`, `35-21` |
| 36 | 24 | `36-01`, `36-02`, `36-03`, `36-04`, `36-05`, `36-06`, `36-07`, `36-09`, `36-10`, `36-11`, `36-12`, `36-13`, `36-14`, `36-16`, `36-17`, `36-18`, `36-19`, `36-21`, `36-22`, `36-23`, `36-24`, `36-25`, `36-26`, `36-27` |
| 37 | 21 | `37-01`, `37-02`, `37-03`, `37-04`, `37-05`, `37-06`, `37-07`, `37-08`, `37-09`, `37-10`, `37-11`, `37-12`, `37-13`, `37-14`, `37-15`, `37-16`, `37-17`, `37-18`, `37-19`, `37-20`, `37-21` |
| 38 | 31 | `38-02`, `38-03`, `38-04`, `38-05`, `38-06`, `38-07`, `38-08`, `38-09`, `38-10`, `38-11`, `38-12`, `38-13`, `38-14`, `38-15`, `38-16`, `38-17`, `38-18`, `38-19`, `38-20`, `38-21`, `38-22`, `38-23`, `38-24`, `38-25`, `38-26`, `38-27`, `38-28`, `38-29`, `38-30`, `38-31`, `38-32` |

## IDs rendered in generated TeX but absent from integrated model (325)

| Section | Count | IDs |
| ---: | ---: | --- |
| 23 | 7 | `23-24`, `23-25`, `23-26`, `23-28`, `23-29`, `23-31`, `23-32` |
| 24 | 37 | `24-03`, `24-07`, `24-09`, `24-10`, `24-13`, `24-14`, `24-15`, `24-16`, `24-18`, `24-19`, `24-20`, `24-24`, `24-25`, `24-26`, `24-27`, `24-28`, `24-29`, `24-31`, `24-32`, `24-33`, `24-34`, `24-36`, `24-37`, `24-38`, `24-40`, `24-42`, `24-43`, `24-44`, `24-45`, `24-46`, `24-48`, `24-50`, `24-51`, `24-52`, `24-53`, `24-55`, `24-57` |
| 25 | 29 | `25-03`, `25-05`, `25-06`, `25-07`, `25-08`, `25-09`, `25-10`, `25-13`, `25-16`, `25-18`, `25-21`, `25-22`, `25-23`, `25-26`, `25-27`, `25-29`, `25-30`, `25-32`, `25-33`, `25-34`, `25-35`, `25-36`, `25-37`, `25-39`, `25-40`, `25-41`, `25-42`, `25-43`, `25-44` |
| 26 | 25 | `26-01`, `26-02`, `26-03`, `26-04`, `26-07`, `26-08`, `26-10`, `26-11`, `26-12`, `26-13`, `26-16`, `26-18`, `26-20`, `26-21`, `26-22`, `26-23`, `26-26`, `26-30`, `26-31`, `26-32`, `26-33`, `26-34`, `26-35`, `26-36`, `26-37` |
| 27 | 16 | `27-01`, `27-03`, `27-05`, `27-07`, `27-09`, `27-10`, `27-11`, `27-12`, `27-13`, `27-14`, `27-15`, `27-16`, `27-17`, `27-18`, `27-19`, `27-20` |
| 28 | 15 | `28-02`, `28-03`, `28-06`, `28-07`, `28-08`, `28-09`, `28-10`, `28-12`, `28-13`, `28-14`, `28-16`, `28-17`, `28-18`, `28-19`, `28-20` |
| 29 | 31 | `29-02`, `29-03`, `29-04`, `29-06`, `29-07`, `29-10`, `29-12`, `29-14`, `29-16`, `29-18`, `29-19`, `29-20`, `29-21`, `29-22`, `29-23`, `29-24`, `29-25`, `29-27`, `29-28`, `29-29`, `29-30`, `29-31`, `29-32`, `29-34`, `29-35`, `29-36`, `29-37`, `29-38`, `29-39`, `29-43`, `29-44` |
| 30 | 16 | `30-03`, `30-04`, `30-05`, `30-06`, `30-07`, `30-08`, `30-09`, `30-10`, `30-12`, `30-13`, `30-16`, `30-17`, `30-18`, `30-19`, `30-20`, `30-22` |
| 31 | 18 | `31-01`, `31-03`, `31-04`, `31-05`, `31-06`, `31-07`, `31-08`, `31-10`, `31-11`, `31-12`, `31-14`, `31-15`, `31-18`, `31-19`, `31-21`, `31-22`, `31-23`, `31-24` |
| 32 | 26 | `32-02`, `32-03`, `32-04`, `32-06`, `32-11`, `32-12`, `32-13`, `32-14`, `32-15`, `32-17`, `32-18`, `32-19`, `32-20`, `32-21`, `32-23`, `32-24`, `32-25`, `32-27`, `32-28`, `32-29`, `32-30`, `32-34`, `32-35`, `32-36`, `32-37`, `32-39` |
| 33 | 23 | `33-03`, `33-04`, `33-06`, `33-07`, `33-08`, `33-09`, `33-10`, `33-11`, `33-12`, `33-14`, `33-16`, `33-17`, `33-18`, `33-19`, `33-22`, `33-23`, `33-24`, `33-26`, `33-27`, `33-28`, `33-32`, `33-33`, `33-34` |
| 34 | 17 | `34-02`, `34-03`, `34-04`, `34-05`, `34-06`, `34-07`, `34-08`, `34-09`, `34-10`, `34-19`, `34-22`, `34-25`, `34-27`, `34-28`, `34-29`, `34-31`, `34-32` |
| 35 | 15 | `35-02`, `35-04`, `35-05`, `35-06`, `35-07`, `35-09`, `35-11`, `35-13`, `35-14`, `35-15`, `35-16`, `35-17`, `35-18`, `35-19`, `35-20` |
| 36 | 14 | `36-02`, `36-03`, `36-04`, `36-09`, `36-10`, `36-13`, `36-16`, `36-17`, `36-19`, `36-21`, `36-23`, `36-24`, `36-25`, `36-27` |
| 37 | 15 | `37-03`, `37-04`, `37-05`, `37-06`, `37-07`, `37-09`, `37-10`, `37-11`, `37-12`, `37-13`, `37-14`, `37-17`, `37-18`, `37-20`, `37-21` |
| 38 | 21 | `38-02`, `38-06`, `38-08`, `38-09`, `38-10`, `38-12`, `38-13`, `38-15`, `38-17`, `38-19`, `38-20`, `38-21`, `38-22`, `38-23`, `38-24`, `38-26`, `38-27`, `38-29`, `38-30`, `38-31`, `38-32` |

## Cross-reference-only IDs intentionally unrendered (3)

| Section | Count | IDs |
| ---: | ---: | --- |
| 01 | 1 | `01-08` |
| 29 | 1 | `29-05` |
| 35 | 1 | `35-01` |

## No-K entries still needing editorial decision (29)

| Section | Count | IDs |
| ---: | ---: | --- |
| 03 | 1 | `03-51` |
| 04 | 1 | `04-46` |
| 06 | 1 | `06-07` |
| 07 | 4 | `07-17`, `07-30`, `07-32`, `07-34` |
| 08 | 2 | `08-20`, `08-23` |
| 10 | 1 | `10-41` |
| 13 | 1 | `13-49` |
| 16 | 1 | `16-25` |
| 17 | 1 | `17-10` |
| 18 | 1 | `18-14` |
| 21 | 1 | `21-32` |
| 22 | 1 | `22-15` |
| 23 | 1 | `23-30` |
| 24 | 1 | `24-06` |
| 30 | 1 | `30-15` |
| 31 | 1 | `31-13` |
| 33 | 2 | `33-21`, `33-31` |
| 35 | 1 | `35-08` |
| 36 | 4 | `36-08`, `36-15`, `36-20`, `36-28` |
| 37 | 1 | `37-22` |
| 38 | 1 | `38-01` |

## Full per-ID status index

| GSC ID | Source page | Verification method | Pipeline status | Integrated mode |
| --- | ---: | --- | --- | --- |
| `01-01` | 71 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `01-02` | 72 | `standard parser` | `hand_only` | `hand_only` |
| `01-03` | 72 | `standard parser` | `hand_only` | `hand_only` |
| `01-04` | 72 | `standard parser` | `hand_only` | `hand_only` |
| `01-05` | 72 | `pdftotext-layout` | `hand_only` | `hand_only` |
| `01-06` | 72 | `standard parser` | `hand_only` | `hand_only` |
| `01-07` | 72 | `standard parser` | `hand_only` | `hand_only` |
| `01-08` | 72 | `standard parser` | `cross_reference_only_unrendered` | `—` |
| `01-09` | 72 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `01-10` | 73 | `standard parser` | `hand_only` | `hand_only` |
| `01-11` | 73 | `parser-pattern` | `hand_only` | `hand_only` |
| `01-12` | 73 | `standard parser` | `hand_only` | `hand_only` |
| `01-13` | 73 | `standard parser` | `hand_only` | `hand_only` |
| `01-14` | 73 | `standard parser` | `hand_only` | `hand_only` |
| `01-15` | 73 | `standard parser` | `hand_only` | `hand_only` |
| `01-16` | 74 | `standard parser` | `hand_only` | `hand_only` |
| `01-17` | 74 | `standard parser` | `hand_only` | `hand_only` |
| `01-18` | 74 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `01-19` | 74 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `01-20` | 74 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `01-21` | 75 | `standard parser` | `hand_only` | `hand_only` |
| `01-22` | 75 | `standard parser` | `hand_only` | `hand_only` |
| `01-23` | 75 | `parser-pattern` | `hand_only` | `hand_only` |
| `01-24` | 75 | `standard parser` | `hand_only` | `hand_only` |
| `01-25` | 76 | `standard parser` | `hand_only` | `hand_only` |
| `01-26` | 76 | `standard parser` | `hand_only` | `hand_only` |
| `01-27` | 76 | `standard parser` | `hand_only` | `hand_only` |
| `01-28` | 76 | `standard parser` | `hand_only` | `hand_only` |
| `01-29` | 76 | `standard parser` | `hand_only` | `hand_only` |
| `01-30` | 77 | `standard parser` | `hand_only` | `hand_only` |
| `01-31` | 77 | `standard parser` | `hand_only` | `hand_only` |
| `01-32` | 77 | `standard parser` | `hand_only` | `hand_only` |
| `01-33` | 77 | `standard parser` | `hand_only` | `hand_only` |
| `01-34` | 77 | `standard parser` | `hand_only` | `hand_only` |
| `01-35` | 77 | `standard parser` | `hand_only` | `hand_only` |
| `01-36` | 78 | `standard parser` | `hand_only` | `hand_only` |
| `01-37` | 78 | `standard parser` | `hand_only` | `hand_only` |
| `01-38` | 78 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `01-39` | 79 | `standard parser` | `hand_only` | `hand_only` |
| `01-40` | 79 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `01-41` | 79 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `01-42` | 79 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `01-43` | 80 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `01-44` | 80 | `standard parser` | `hand_only` | `hand_only` |
| `01-45` | 80 | `standard parser` | `hand_only` | `hand_only` |
| `01-46` | 81 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `01-47` | 81 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `01-48` | 81 | `standard parser` | `hand_only` | `hand_only` |
| `01-49` | 81 | `standard parser` | `hand_only` | `hand_only` |
| `01-50` | 81 | `standard parser` | `hand_only` | `hand_only` |
| `01-51` | 81 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `01-52` | 82 | `standard parser` | `hand_only` | `hand_only` |
| `01-53` | 82 | `standard parser` | `hand_only` | `hand_only` |
| `01-54` | 82 | `standard parser` | `hand_only` | `hand_only` |
| `01-55` | 82 | `pdftotext-layout` | `hand_only` | `hand_only` |
| `01-56` | 82 | `standard parser` | `hand_only` | `hand_only` |
| `01-57` | 83 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `01-58` | 84 | `standard parser` | `hand_only` | `hand_only` |
| `01-59` | 84 | `standard parser` | `hand_only` | `hand_only` |
| `01-60` | 84 | `parser-pattern` | `hand_only` | `hand_only` |
| `01-61` | 84 | `standard parser` | `hand_only` | `hand_only` |
| `01-62` | 84 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `01-63` | 84 | `standard parser` | `hand_only` | `hand_only` |
| `01-64` | 85 | `standard parser` | `hand_only` | `hand_only` |
| `01-65` | 85 | `standard parser` | `hand_only` | `hand_only` |
| `01-66` | 85 | `standard parser` | `hand_only` | `hand_only` |
| `01-67` | 85 | `standard parser` | `hand_only` | `hand_only` |
| `01-68` | 86 | `standard parser` | `hand_only` | `hand_only` |
| `01-69` | 87 | `standard parser` | `hand_only` | `hand_only` |
| `01-70` | 87 | `standard parser` | `hand_only` | `hand_only` |
| `01-71` | 87 | `standard parser` | `hand_only` | `hand_only` |
| `01-72` | 87 | `standard parser` | `hand_only` | `hand_only` |
| `01-73` | 88 | `standard parser` | `hand_only` | `hand_only` |
| `02-01` | 90 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-02` | 91 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-03` | 91 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-04` | 91 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-05` | 91 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-06` | 91 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-07` | 92 | `standard parser` | `hand_only` | `hand_only` |
| `02-08` | 92 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-09` | 92 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-10` | 92 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-11` | 93 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-12` | 93 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-13` | 93 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-14` | 93 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-15` | 93 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-16` | 93 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-17` | 94 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-18` | 94 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-19` | 94 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-20` | 94 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-21` | 94 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-22` | 94 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-23` | 95 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-24` | 95 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-25` | 95 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-26` | 95 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-27` | 96 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-28` | 96 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-29` | 96 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-30` | 96 | `standard parser` | `hand_only` | `hand_only` |
| `02-31` | 96 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-32` | 97 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-33` | 97 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-34` | 98 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-35` | 98 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-36` | 98 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-37` | 98 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-38` | 98 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-39` | 98 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `02-40` | 99 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-01` | 100 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-02` | 100 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-03` | 100 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-04` | 101 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-05` | 101 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-06` | 101 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-07` | 101 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-08` | 101 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-09` | 101 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-10` | 101 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-11` | 101 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-12` | 102 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-13` | 102 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-14` | 102 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-15` | 102 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-16` | 102 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-17` | 103 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-18` | 103 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-19` | 103 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-20` | 103 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-21` | 104 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-22` | 104 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-23` | 104 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-24` | 104 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-25` | 105 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-26` | 105 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-27` | 105 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-28` | 105 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-29` | 105 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-30` | 106 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-31` | 106 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-32` | 106 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-33` | 107 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-34` | 107 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-35` | 107 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-36` | 107 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-37` | 107 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-38` | 107 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-39` | 108 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-40` | 109 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-41` | 109 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-42` | 109 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-43` | 109 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-44` | 110 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-45` | 110 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-46` | 110 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-47` | 110 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-48` | 110 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-49` | 111 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-50` | 111 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-51` | 111 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `03-52` | 111 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-53` | 112 | `parser-pattern` | `source_only_no_packet` | `—` |
| `03-54` | 112 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-55` | 112 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-56` | 112 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-57` | 112 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-58` | 113 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-59` | 113 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-60` | 113 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-61` | 113 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-62` | 114 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-63` | 114 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-64` | 114 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-65` | 114 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-66` | 115 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-67` | 115 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-68` | 115 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `03-69` | 115 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-01` | 117 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-02` | 117 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-03` | 117 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-04` | 117 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-05` | 118 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-06` | 118 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-07` | 118 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-08` | 119 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-09` | 119 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-10` | 119 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-11` | 119 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-12` | 119 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-13` | 120 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-14` | 120 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-15` | 120 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-16` | 120 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-17` | 120 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-18` | 121 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-19` | 121 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-20` | 121 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-21` | 121 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-22` | 121 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-23` | 122 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-24` | 122 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-25` | 122 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-26` | 122 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-27` | 123 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-28` | 123 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-29` | 123 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-30` | 123 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-31` | 124 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-32` | 124 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-33` | 124 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-34` | 124 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-35` | 125 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-36` | 125 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-37` | 125 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-38` | 125 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-39` | 125 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-40` | 125 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-41` | 126 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-42` | 126 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-43` | 126 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-44` | 126 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-45` | 126 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-46` | 127 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `04-47` | 127 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-48` | 127 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-49` | 127 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-50` | 127 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-51` | 128 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-52` | 128 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-53` | 128 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-54` | 128 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-55` | 129 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-56` | 129 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-57` | 129 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-58` | 129 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-59` | 129 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-60` | 129 | `parser-pattern` | `source_only_no_packet` | `—` |
| `04-61` | 129 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-62` | 130 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-63` | 130 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-64` | 130 | `standard parser` | `hand_only` | `hand_only` |
| `04-65` | 131 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `04-66` | 131 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-01` | 132 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-02` | 132 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-03` | 132 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-04` | 132 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-05` | 132 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-06` | 132 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-07` | 133 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-08` | 133 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-09` | 133 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-10` | 133 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-11` | 133 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-12` | 133 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-13` | 134 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-14` | 134 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-15` | 134 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-16` | 134 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-17` | 135 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-18` | 135 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-19` | 135 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-20` | 135 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-21` | 135 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-22` | 135 | `parser-pattern` | `source_only_no_packet` | `—` |
| `05-23` | 136 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-24` | 136 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-25` | 136 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-26` | 136 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-27` | 136 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-28` | 136 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-29` | 136 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-30` | 137 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-31` | 137 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-32` | 137 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-33` | 137 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-34` | 138 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-35` | 138 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-36` | 138 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-37` | 138 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-38` | 138 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `05-39` | 138 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-01` | 139 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-02` | 139 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-03` | 139 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-04` | 139 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-05` | 139 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-06` | 140 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-07` | 140 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `06-08` | 140 | `parser-pattern` | `source_only_no_packet` | `—` |
| `06-09` | 140 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-10` | 140 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-11` | 140 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-12` | 140 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-13` | 141 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-14` | 141 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-15` | 141 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-16` | 141 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-17` | 141 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-18` | 141 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-19` | 142 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-20` | 142 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-21` | 142 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-22` | 142 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-23` | 142 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `06-24` | 143 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-01` | 145 | `parser-pattern` | `source_only_no_packet` | `—` |
| `07-02` | 145 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-03` | 145 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-04` | 146 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-05` | 146 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-06` | 146 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-07` | 146 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-08` | 147 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-09` | 147 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-10` | 148 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-11` | 148 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-12` | 148 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-13` | 149 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-14` | 149 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-15` | 150 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-16` | 150 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-17` | 150 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `07-18` | 150 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-19` | 150 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-20` | 150 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-21` | 151 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-22` | 151 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-23` | 151 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-24` | 151 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-25` | 151 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-26` | 152 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-27` | 152 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-28` | 152 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-29` | 152 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-30` | 153 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `07-31` | 153 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-32` | 153 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `07-33` | 153 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `07-34` | 153 | `parser-pattern` | `no_k_source_id_unrendered` | `—` |
| `08-01` | 154 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-02` | 154 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-03` | 155 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-04` | 155 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-05` | 155 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-06` | 155 | `parser-pattern` | `source_only_no_packet` | `—` |
| `08-07` | 155 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-08` | 155 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-09` | 155 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-10` | 156 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-11` | 156 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-12` | 156 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-13` | 156 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-14` | 157 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-15` | 157 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-16` | 157 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-17` | 157 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-18` | 158 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-19` | 158 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-20` | 158 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `08-21` | 158 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-22` | 158 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `08-23` | 159 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `08-24` | 159 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-01` | 160 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-02` | 161 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-03` | 161 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-04` | 161 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-05` | 161 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-06` | 161 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-07` | 161 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-08` | 162 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-09` | 162 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-10` | 162 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-11` | 162 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-12` | 163 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-13` | 163 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-14` | 164 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-15` | 164 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-16` | 164 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-17` | 164 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-18` | 165 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-19` | 165 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-20` | 165 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-21` | 165 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-22` | 165 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-23` | 166 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-24` | 166 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-25` | 166 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-26` | 167 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-27` | 167 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-28` | 167 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-29` | 168 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-30` | 168 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-31` | 168 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-32` | 169 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `09-33` | 169 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-01` | 170 | `standard parser` | `hand_only` | `hand_only` |
| `10-02` | 171 | `standard parser` | `hand_only` | `hand_only` |
| `10-03` | 171 | `standard parser` | `hand_only` | `hand_only` |
| `10-04` | 171 | `standard parser` | `hand_only` | `hand_only` |
| `10-05` | 171 | `standard parser` | `hand_only` | `hand_only` |
| `10-06` | 171 | `standard parser` | `hand_only` | `hand_only` |
| `10-07` | 172 | `standard parser` | `hand_only` | `hand_only` |
| `10-08` | 172 | `standard parser` | `hand_only` | `hand_only` |
| `10-09` | 172 | `standard parser` | `hand_only` | `hand_only` |
| `10-10` | 172 | `standard parser` | `hand_only` | `hand_only` |
| `10-11` | 173 | `standard parser` | `hand_only` | `hand_only` |
| `10-12` | 173 | `standard parser` | `hand_only` | `hand_only` |
| `10-13` | 173 | `standard parser` | `hand_only` | `hand_only` |
| `10-14` | 173 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-15` | 174 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-16` | 174 | `standard parser` | `hand_only` | `hand_only` |
| `10-17` | 174 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-18` | 174 | `standard parser` | `hand_only` | `hand_only` |
| `10-19` | 174 | `standard parser` | `hand_only` | `hand_only` |
| `10-20` | 175 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-21` | 175 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-22` | 175 | `standard parser` | `hand_only` | `hand_only` |
| `10-23` | 175 | `standard parser` | `hand_only` | `hand_only` |
| `10-24` | 176 | `standard parser` | `hand_only` | `hand_only` |
| `10-25` | 176 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-26` | 176 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-27` | 176 | `standard parser` | `hand_only` | `hand_only` |
| `10-28` | 176 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-29` | 176 | `standard parser` | `hand_only` | `hand_only` |
| `10-30` | 177 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-31` | 177 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-32` | 178 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-33` | 178 | `standard parser` | `hand_only` | `hand_only` |
| `10-34` | 178 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-35` | 178 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-36` | 179 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-37` | 179 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-38` | 180 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-39` | 180 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-40` | 180 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `10-41` | 180 | `parser-pattern` | `no_k_source_id_unrendered` | `—` |
| `11-01` | 181 | `parser-pattern` | `source_only_no_packet` | `—` |
| `11-02` | 181 | `parser-pattern` | `source_only_no_packet` | `—` |
| `11-03` | 181 | `parser-pattern` | `source_only_no_packet` | `—` |
| `11-04` | 181 | `parser-pattern` | `source_only_no_packet` | `—` |
| `11-05` | 182 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-06` | 182 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-07` | 182 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-08` | 182 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-09` | 182 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-10` | 182 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-11` | 182 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-12` | 182 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-13` | 183 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-14` | 183 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-15` | 184 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-16` | 184 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-17` | 184 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-18` | 184 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-19` | 184 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-20` | 185 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-21` | 185 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-22` | 185 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-23` | 185 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `11-24` | 186 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-01` | 187 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-02` | 188 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-03` | 188 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-04` | 188 | `parser-pattern` | `source_only_no_packet` | `—` |
| `12-05` | 189 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-06` | 189 | `parser-pattern` | `source_only_no_packet` | `—` |
| `12-07` | 189 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-08` | 189 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-09` | 190 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-10` | 190 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-11` | 191 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-12` | 191 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-13` | 191 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-14` | 192 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-15` | 192 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-16` | 192 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-17` | 192 | `parser-pattern` | `source_only_no_packet` | `—` |
| `12-18` | 192 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-19` | 192 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-20` | 193 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-21` | 193 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-22` | 193 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-23` | 193 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-24` | 193 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-25` | 193 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-26` | 194 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `12-27` | 194 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-01` | 196 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-02` | 196 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-03` | 196 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-04` | 196 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-05` | 196 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-06` | 196 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-07` | 196 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-08` | 196 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-09` | 197 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-10` | 197 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-11` | 197 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-12` | 197 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-13` | 197 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-14` | 197 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-15` | 197 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-16` | 198 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-17` | 198 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-18` | 198 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-19` | 198 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-20` | 198 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-21` | 198 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-22` | 199 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-23` | 199 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-24` | 199 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-25` | 199 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-26` | 199 | `standard parser` | `hand_only` | `hand_only` |
| `13-27` | 200 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-28` | 200 | `parser-pattern` | `source_only_no_packet` | `—` |
| `13-29` | 200 | `parser-pattern` | `source_only_no_packet` | `—` |
| `13-30` | 200 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-31` | 201 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-32` | 201 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-33` | 201 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-34` | 202 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-35` | 202 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-36` | 202 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-37` | 202 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-38` | 202 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-39` | 202 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-40` | 203 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-41` | 203 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-42` | 203 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-43` | 203 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-44` | 203 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-45` | 203 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-46` | 204 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-47` | 204 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-48` | 205 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-49` | 205 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `13-50` | 205 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-51` | 205 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-52` | 205 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-53` | 205 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-54` | 205 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-55` | 206 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-56` | 206 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-57` | 206 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-58` | 206 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-59` | 206 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-60` | 206 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-61` | 207 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-62` | 207 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-63` | 207 | `pdftotext-layout` | `source_only_no_packet` | `—` |
| `13-64` | 207 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-65` | 207 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-66` | 207 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-67` | 207 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-68` | 207 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-69` | 207 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-70` | 207 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-71` | 207 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-72` | 208 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-73` | 208 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-74` | 209 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-75` | 209 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-76` | 209 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-77` | 209 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `13-78` | 209 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-01` | 210 | `pdf-image` | `source_only_no_packet` | `—` |
| `14-02` | 210 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-03` | 210 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-04` | 211 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-05` | 211 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-06` | 211 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-07` | 211 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-08` | 211 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-09` | 212 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-10` | 212 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-11` | 212 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-12` | 212 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-13` | 212 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-14` | 212 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-15` | 212 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-16` | 213 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-17` | 213 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-18` | 213 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-19` | 213 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-20` | 213 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-21` | 214 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-22` | 214 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-23` | 214 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-24` | 214 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `14-25` | 214 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-01` | 215 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-02` | 215 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-03` | 215 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-04` | 215 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-05` | 216 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-06` | 216 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-07` | 216 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-08` | 216 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-09` | 216 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-10` | 216 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-11` | 217 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-12` | 217 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-13` | 217 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-14` | 217 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `15-15` | 217 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-01` | 218 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-02` | 219 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-03` | 219 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-04` | 220 | `parser-pattern` | `source_only_no_packet` | `—` |
| `16-05` | 220 | `parser-pattern` | `source_only_no_packet` | `—` |
| `16-06` | 220 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-07` | 221 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-08` | 221 | `parser-pattern` | `generated_missing_series` | `generated_missing_series` |
| `16-09` | 221 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-10` | 221 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-11` | 222 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-12` | 222 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-13` | 222 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-14` | 222 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-15` | 223 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-16` | 223 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-17` | 224 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-18` | 224 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-19` | 224 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-20` | 224 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-21` | 224 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-22` | 225 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-23` | 225 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-24` | 225 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-25` | 225 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `16-26` | 226 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-27` | 226 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-28` | 226 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-29` | 226 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-30` | 226 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-31` | 226 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-32` | 227 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-33` | 227 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-34` | 228 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-35` | 228 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-36` | 228 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-37` | 228 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-38` | 228 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-39` | 228 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-40` | 228 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-41` | 229 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-42` | 229 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-43` | 229 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-44` | 229 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `16-45` | 229 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-01` | 231 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-02` | 231 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-03` | 231 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-04` | 231 | `pdf-image` | `source_only_no_packet` | `—` |
| `17-05` | 231 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-06` | 232 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-07` | 232 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-08` | 232 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-09` | 233 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-10` | 233 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `17-11` | 233 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-12` | 233 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-13` | 233 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-14` | 233 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-15` | 233 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `17-16` | 234 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `18-01` | 235 | `parser-pattern` | `hand_only` | `hand_only` |
| `18-02` | 236 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `18-03` | 237 | `standard parser` | `hand_only` | `hand_only` |
| `18-04` | 237 | `standard parser` | `hand_only` | `hand_only` |
| `18-05` | 237 | `standard parser` | `hand_only` | `hand_only` |
| `18-06` | 238 | `standard parser` | `hand_only` | `hand_only` |
| `18-07` | 238 | `standard parser` | `hand_only` | `hand_only` |
| `18-08` | 238 | `standard parser` | `hand_only` | `hand_only` |
| `18-09` | 239 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `18-10` | 240 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `18-11` | 240 | `standard parser` | `hand_only` | `hand_only` |
| `18-12` | 240 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `18-13` | 241 | `standard parser` | `hand_only` | `hand_only` |
| `18-14` | 241 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `18-15` | 241 | `standard parser` | `hand_only` | `hand_only` |
| `18-16` | 241 | `standard parser` | `hand_only` | `hand_only` |
| `18-17` | 242 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `18-18` | 242 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `18-19` | 243 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `19-01` | 244 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `19-02` | 244 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `19-03` | 245 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `19-04` | 245 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `19-05` | 245 | `standard parser` | `hand_only` | `hand_only` |
| `19-06` | 245 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `19-07` | 245 | `standard parser` | `hand_only` | `hand_only` |
| `19-08` | 246 | `standard parser` | `hand_only` | `hand_only` |
| `19-09` | 246 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `19-10` | 246 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `19-11` | 246 | `standard parser` | `hand_only` | `hand_only` |
| `19-12` | 246 | `standard parser` | `hand_only` | `hand_only` |
| `19-13` | 247 | `standard parser` | `hand_only` | `hand_only` |
| `19-14` | 247 | `standard parser` | `hand_only` | `hand_only` |
| `19-15` | 247 | `standard parser` | `hand_only` | `hand_only` |
| `19-16` | 247 | `standard parser` | `hand_only` | `hand_only` |
| `19-17` | 247 | `standard parser` | `hand_only` | `hand_only` |
| `19-18` | 248 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `19-19` | 248 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `19-20` | 248 | `pdf-image` | `source_only_no_packet` | `—` |
| `19-21` | 248 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `19-22` | 248 | `standard parser` | `hand_with_generated_addenda` | `hand_with_generated_additions` |
| `19-23` | 249 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-01` | 251 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-02` | 251 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-03` | 251 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-04` | 252 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-05` | 252 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-06` | 252 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-07` | 252 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-08` | 252 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-09` | 252 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-10` | 252 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-11` | 253 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-12` | 253 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-13` | 253 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-14` | 253 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-15` | 253 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-16` | 253 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-17` | 254 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-18` | 254 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `20-19` | 254 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-01` | 255 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-02` | 256 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-03` | 256 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-04` | 257 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-05` | 257 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-06` | 257 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-07` | 257 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-08` | 257 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-09` | 257 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-10` | 257 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-11` | 257 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-12` | 258 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-13` | 258 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-14` | 258 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-15` | 258 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-16` | 259 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-17` | 259 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-18` | 259 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-19` | 259 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-20` | 259 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-21` | 259 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-22` | 259 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-23` | 260 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-24` | 260 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-25` | 260 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-26` | 260 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-27` | 261 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-28` | 261 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-29` | 261 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-30` | 262 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-31` | 262 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-32` | 262 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `21-33` | 263 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-34` | 263 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-35` | 263 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-36` | 263 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-37` | 263 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `21-38` | 263 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-01` | 264 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-02` | 265 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-03` | 265 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-04` | 265 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-05` | 266 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-06` | 266 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-07` | 266 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-08` | 266 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-09` | 266 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-10` | 266 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-11` | 267 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-12` | 267 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-13` | 267 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-14` | 268 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-15` | 268 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `22-16` | 268 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-17` | 268 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-18` | 268 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `22-19` | 268 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-01` | 269 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-02` | 269 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-03` | 269 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-04` | 270 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-05` | 270 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-06` | 270 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-07` | 270 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-08` | 271 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-09` | 271 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-10` | 271 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-11` | 271 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-12` | 272 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-13` | 272 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-14` | 272 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-15` | 272 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-16` | 272 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-17` | 272 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-18` | 273 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-19` | 273 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-20` | 273 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-21` | 273 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-22` | 273 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-23` | 273 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-24` | 274 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `23-25` | 274 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `23-26` | 274 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `23-27` | 274 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `23-28` | 275 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `23-29` | 275 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `23-30` | 275 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `23-31` | 275 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `23-32` | 275 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-01` | 276 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-02` | 277 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-03` | 277 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-04` | 277 | `parser-pattern` | `source_only_no_packet` | `—` |
| `24-05` | 277 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-06` | 277 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `24-07` | 278 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-08` | 278 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-09` | 278 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-10` | 278 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-11` | 278 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-12` | 279 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-13` | 279 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-14` | 279 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-15` | 279 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-16` | 279 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-17` | 279 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-18` | 280 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-19` | 280 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-20` | 280 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-21` | 280 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-22` | 281 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-23` | 281 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-24` | 281 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-25` | 281 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-26` | 282 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-27` | 282 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-28` | 282 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-29` | 282 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-30` | 282 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-31` | 282 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-32` | 282 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-33` | 283 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-34` | 283 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-35` | 283 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-36` | 283 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-37` | 284 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-38` | 284 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-39` | 284 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-40` | 284 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-41` | 284 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-42` | 285 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-43` | 285 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-44` | 285 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-45` | 285 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-46` | 286 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-47` | 286 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-48` | 286 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-49` | 286 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-50` | 286 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-51` | 287 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-52` | 287 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-53` | 287 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-54` | 287 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-55` | 287 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-56` | 288 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `24-57` | 288 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `24-58` | 288 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-01` | 290 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-02` | 290 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-03` | 290 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-04` | 290 | `parser-pattern` | `source_only_no_packet` | `—` |
| `25-05` | 291 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-06` | 291 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-07` | 291 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-08` | 291 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-09` | 291 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-10` | 291 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-11` | 291 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-12` | 292 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-13` | 292 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-14` | 292 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-15` | 293 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-16` | 293 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-17` | 293 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-18` | 294 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-19` | 294 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-20` | 295 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-21` | 295 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-22` | 295 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-23` | 295 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-24` | 295 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-25` | 295 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-26` | 296 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-27` | 296 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-28` | 296 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-29` | 297 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-30` | 297 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-31` | 297 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-32` | 297 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-33` | 297 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-34` | 297 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-35` | 298 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-36` | 298 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-37` | 298 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-38` | 298 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `25-39` | 298 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-40` | 298 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-41` | 298 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-42` | 299 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-43` | 299 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `25-44` | 299 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-01` | 301 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-02` | 301 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-03` | 301 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-04` | 301 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-05` | 301 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `26-06` | 301 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `26-07` | 302 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-08` | 302 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-09` | 302 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `26-10` | 302 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-11` | 303 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-12` | 303 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-13` | 303 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-14` | 303 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `26-15` | 303 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `26-16` | 304 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-17` | 304 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `26-18` | 304 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-19` | 304 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `26-20` | 305 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-21` | 305 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-22` | 305 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-23` | 305 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-24` | 305 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `26-25` | 306 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `26-26` | 306 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-27` | 306 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `26-28` | 307 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `26-29` | 307 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `26-30` | 308 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-31` | 308 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-32` | 308 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-33` | 308 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-34` | 308 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-35` | 308 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-36` | 308 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-37` | 309 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `26-38` | 309 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `26-39` | 310 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `27-01` | 311 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-02` | 311 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `27-03` | 311 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-04` | 311 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `27-05` | 312 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-06` | 312 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `27-07` | 312 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-08` | 312 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `27-09` | 313 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-10` | 313 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-11` | 313 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-12` | 313 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-13` | 313 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-14` | 313 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-15` | 313 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-16` | 313 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-17` | 314 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-18` | 314 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-19` | 314 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `27-20` | 314 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-01` | 316 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `28-02` | 316 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-03` | 317 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-04` | 317 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `28-05` | 317 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `28-06` | 317 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-07` | 317 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-08` | 318 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-09` | 318 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-10` | 318 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-11` | 318 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `28-12` | 319 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-13` | 319 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-14` | 319 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-15` | 319 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `28-16` | 320 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-17` | 320 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-18` | 320 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-19` | 320 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `28-20` | 320 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-01` | 321 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `29-02` | 322 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-03` | 322 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-04` | 322 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-05` | 322 | `standard parser` | `cross_reference_only_unrendered` | `—` |
| `29-06` | 322 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-07` | 322 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-08` | 322 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `29-09` | 322 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `29-10` | 323 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-11` | 323 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `29-12` | 323 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-13` | 324 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `29-14` | 324 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-15` | 324 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `29-16` | 325 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-17` | 325 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `29-18` | 325 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-19` | 325 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-20` | 325 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-21` | 325 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-22` | 325 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-23` | 325 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-24` | 326 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-25` | 326 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-26` | 326 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `29-27` | 326 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-28` | 326 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-29` | 326 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-30` | 327 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-31` | 327 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-32` | 327 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-33` | 327 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `29-34` | 327 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-35` | 328 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-36` | 328 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-37` | 328 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-38` | 328 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-39` | 328 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-40` | 328 | `parser-pattern` | `source_only_no_packet` | `—` |
| `29-41` | 328 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `29-42` | 329 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `29-43` | 329 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `29-44` | 329 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-01` | 330 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `30-02` | 331 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `30-03` | 331 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-04` | 331 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-05` | 331 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-06` | 331 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-07` | 331 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-08` | 331 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-09` | 331 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-10` | 332 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-11` | 332 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `30-12` | 332 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-13` | 332 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-14` | 332 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `30-15` | 333 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `30-16` | 333 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-17` | 333 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-18` | 334 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-19` | 334 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-20` | 334 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `30-21` | 334 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `30-22` | 335 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-01` | 336 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-02` | 337 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `31-03` | 337 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-04` | 337 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-05` | 337 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-06` | 338 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-07` | 338 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-08` | 338 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-09` | 338 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `31-10` | 338 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-11` | 338 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-12` | 338 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-13` | 338 | `pdf-image` | `no_k_source_id_unrendered` | `—` |
| `31-14` | 338 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-15` | 338 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-16` | 338 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `31-17` | 339 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `31-18` | 339 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-19` | 339 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-20` | 340 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `31-21` | 340 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-22` | 340 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-23` | 340 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `31-24` | 340 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-01` | 341 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `32-02` | 342 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-03` | 342 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-04` | 342 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-05` | 342 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `32-06` | 342 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-07` | 342 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `32-08` | 343 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `32-09` | 343 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `32-10` | 344 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `32-11` | 344 | `pdf-image` | `stale_or_inconsistent_report_state` | `—` |
| `32-12` | 344 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-13` | 344 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-14` | 344 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-15` | 344 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-16` | 344 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `32-17` | 345 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-18` | 345 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-19` | 345 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-20` | 345 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-21` | 346 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-22` | 346 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `32-23` | 346 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-24` | 346 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-25` | 346 | `pdf-image` | `stale_or_inconsistent_report_state` | `—` |
| `32-26` | 346 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `32-27` | 346 | `pdf-image` | `stale_or_inconsistent_report_state` | `—` |
| `32-28` | 346 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-29` | 347 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-30` | 347 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-31` | 347 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `32-32` | 347 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `32-33` | 347 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `32-34` | 348 | `pdf-image` | `stale_or_inconsistent_report_state` | `—` |
| `32-35` | 348 | `pdf-image` | `stale_or_inconsistent_report_state` | `—` |
| `32-36` | 348 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-37` | 348 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-38` | 348 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `32-39` | 348 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `32-40` | 348 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `33-01` | 351 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `33-02` | 351 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `33-03` | 351 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-04` | 351 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-05` | 352 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `33-06` | 352 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-07` | 352 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-08` | 352 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-09` | 352 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-10` | 352 | `pdf-image` | `stale_or_inconsistent_report_state` | `—` |
| `33-11` | 352 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-12` | 352 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-13` | 353 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `33-14` | 353 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-15` | 353 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `33-16` | 353 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-17` | 353 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-18` | 354 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-19` | 354 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-20` | 354 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `33-21` | 354 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `33-22` | 354 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-23` | 354 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-24` | 354 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-25` | 354 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `33-26` | 355 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-27` | 355 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-28` | 355 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-29` | 355 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `33-30` | 356 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `33-31` | 356 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `33-32` | 356 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-33` | 357 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-34` | 357 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `33-35` | 357 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `33-36` | 357 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-01` | 358 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-02` | 359 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-03` | 359 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-04` | 359 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-05` | 359 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-06` | 359 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-07` | 359 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-08` | 359 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-09` | 359 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-10` | 359 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-11` | 359 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-12` | 360 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-13` | 360 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-14` | 360 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-15` | 361 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-16` | 361 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-17` | 361 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-18` | 362 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-19` | 362 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-20` | 362 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-21` | 363 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-22` | 363 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-23` | 363 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-24` | 364 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-25` | 364 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-26` | 364 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-27` | 364 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-28` | 364 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-29` | 365 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-30` | 365 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `34-31` | 365 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `34-32` | 365 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-01` | 366 | `standard parser` | `cross_reference_only_unrendered` | `—` |
| `35-02` | 367 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-03` | 367 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `35-04` | 367 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-05` | 368 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-06` | 368 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-07` | 368 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-08` | 368 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `35-09` | 368 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-10` | 368 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `35-11` | 368 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-12` | 368 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `35-13` | 369 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-14` | 369 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-15` | 369 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-16` | 369 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-17` | 369 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-18` | 369 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-19` | 370 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-20` | 370 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `35-21` | 370 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `36-01` | 371 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `36-02` | 371 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-03` | 372 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-04` | 372 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-05` | 372 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `36-06` | 372 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `36-07` | 373 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `36-08` | 373 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `36-09` | 374 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-10` | 374 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-11` | 374 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `36-12` | 375 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `36-13` | 375 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-14` | 375 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `36-15` | 376 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `36-16` | 376 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-17` | 376 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-18` | 376 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `36-19` | 376 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-20` | 376 | `pdftotext-layout` | `no_k_source_id_unrendered` | `—` |
| `36-21` | 377 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-22` | 377 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `36-23` | 377 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-24` | 377 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-25` | 377 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-26` | 378 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `36-27` | 378 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `36-28` | 378 | `parser-pattern` | `no_k_source_id_unrendered` | `—` |
| `37-01` | 379 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `37-02` | 379 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `37-03` | 380 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-04` | 380 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-05` | 380 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-06` | 380 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-07` | 380 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-08` | 380 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `37-09` | 381 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-10` | 381 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-11` | 381 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-12` | 381 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-13` | 381 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-14` | 381 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-15` | 381 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `37-16` | 382 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `37-17` | 382 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-18` | 382 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-19` | 382 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `37-20` | 383 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-21` | 383 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `37-22` | 383 | `parser-pattern` | `no_k_source_id_unrendered` | `—` |
| `38-01` | 385 | `pdf-image` | `no_k_source_id_unrendered` | `—` |
| `38-02` | 385 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-03` | 385 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `38-04` | 386 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `38-05` | 386 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `38-06` | 387 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-07` | 387 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `38-08` | 387 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-09` | 387 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-10` | 387 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-11` | 387 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `38-12` | 388 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-13` | 388 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-14` | 388 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `38-15` | 389 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-16` | 389 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `38-17` | 389 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-18` | 389 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `38-19` | 390 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-20` | 390 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-21` | 390 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-22` | 390 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-23` | 390 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-24` | 390 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-25` | 391 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `38-26` | 391 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-27` | 391 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-28` | 392 | `standard parser` | `generated_missing_series` | `generated_missing_series` |
| `38-29` | 392 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-30` | 393 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-31` | 393 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |
| `38-32` | 393 | `standard parser` | `stale_or_inconsistent_report_state` | `—` |

---
Generated by `scripts/audit_source_to_pipeline_coverage.py`.
This report is distinct from source-sequence integrity and Wikiversity cross-check reports.
