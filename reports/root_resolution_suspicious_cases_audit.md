# Root resolution suspicious cases audit

Rows here keep the provisional human-choice root visible while recording the mixed evidence that still needs editorial adjudication.
- Missing-series packets inspected: 1129
- Suspicious rows included: 1
- Shengfu final -l is mapped to BS-style -y in display roots.
- Shengfu g/ɢ/q + l clusters are normalized as L-type evidence before packet comparison.

| GSC ID | Head graph | Provisional root | Source | Packet BS consensus root | Packet Shengfu consensus root | Why flagged |
| --- | --- | --- | --- | --- | --- | --- |
| `06-13` | 灷 | `lum` | `needs_human_root_choice` | lyṅ (packet_bs_majority) | lum (packet_shengfu_majority) | The rejected 06-13 g- came from undotted Shengfu ɡl rows, not from B&S. B&S evidence for the key local forms is L-type. The resolver now treats Shengfu g/ɢ/q + l clusters as L-type unless an explicit source override says otherwise. The packet is flagged as needs-human-root-choice. |
