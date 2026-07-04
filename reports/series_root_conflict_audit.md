# Series root conflict audit

Rows include packets where the selected root conflicts with packet-level evidence,
or where priority IDs require explicit review tracking.
- Missing-series packets inspected: 1129
- Conflict/priority rows included: 12
- Automatically changed by resolver: 1
- Shengfu final -l is mapped to BS-style -y in display roots.


| GSC ID | Head graph | Current resolved root | Current source | MC forms | Dominant MC coda | Candidate node roots | Packet BS consensus root | Packet shengfu majority root | Recommended action | Changed automatically? |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| `04-49` | 玆 | `ɡin` | `head_graph_shengfu_head` | tsi, dzi, dziH | — | 茲→tsy (desc=2, bs=2) | tsy (packet_bs_consensus) | sy (packet_shengfu_majority) | Manual review: candidate/node/packet consensus disagrees with current head-graph shengfu root. | no |
| `07-09` | 巂 | `ɡuy` | `packet_shengfu_majority` | ḫwey, hiwie, hwey | — | 巂→ɡu (desc=5, bs=0) | — | ɡuy (packet_shengfu_majority) | The Shengfu cue is usable, but the normalizer was dropping final -l. Since Shengfu -l corresponds to BS-style -y, the root is corrected from bare ɡu to ɡuy. | no |
| `07-22` | 蠡 | `rey` | `head_graph_supported_root` | leyX, lwaX, leyH, lie | — | 蠡→lon (desc=2, bs=0) | — | rey (packet_shengfu_majority) | The local Shengfu evidence points to a -y root after applying the Shengfu -l -> BS -y mapping. The former lon value came from cross-series 彖 evidence and is retained as non-selected component evidence. | no |
| `07-31` | 弭 | `mey` | `head_graph_shengfu_head` | myieX, mey | — | 弭→me (desc=2, bs=0) | — | mey (packet_shengfu_majority) | Manual review: candidate/node/packet consensus disagrees with current head-graph shengfu root. | no |
| `11-07` | 勖 | `mok` | `head_graph_shengfu_head` | hiəwk | — | — | — | — | Priority review: monitor known head-graph-sensitive case. | no |
| `13-37` | 狖 | `lu` | `head_graph_shengfu_head` | yuwH | — | — | — | — | Priority review: monitor known head-graph-sensitive case. | no |
| `13-56` | 皂 | `su` | `head_graph_shengfu_head` | dzawX | — | 皂→su (desc=1, bs=1) | — | — | Priority review: monitor known head-graph-sensitive case. | no |
| `13-60` | 㕚 | `su` | `head_graph_shengfu_head` | tṣaewX, tsawX, saw, sawX, tshawX, siuwX, tshek | — | 蚤→su (desc=5, bs=3) | su (packet_bs_majority) | su (packet_shengfu_majority) | Priority review: monitor known head-graph-sensitive case. | no |
| `13-62` | 蒐 | `su` | `head_graph_shengfu_head` | ṣiuw | — | — | — | — | Priority review: monitor known head-graph-sensitive case. | no |
| `13-68` | 虣 | `pok` | `head_graph_shengfu_head` | bawH | — | — | — | — | Priority review: monitor known head-graph-sensitive case. | no |
| `14-14` | 賣 | `lok` | `head_graph_lexical_root_conflicts_with_family_root` | yuwk, dek, duwk, duwH, jiəwk, ziəwk | k | 賣→lok (desc=17, bs=6) | lok (packet_bs_consensus) | ɡlok (packet_shengfu_majority) | Auto-corrected to packet family root (retain and monitor). | yes |
| `35-10` | 枼 | `lep` | `head_graph_shengfu_head` | yiep, dep, sep, śiet, źiet, śiep | p | 枼→lep (desc=12, bs=2) | — | ɡlep (packet_shengfu_majority) | Manual review: candidate/node/packet consensus disagrees with current head-graph shengfu root. | no |
