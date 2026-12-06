"""Account conservatively for each block extracted from the hand-authored source."""
from __future__ import annotations

import json
from pathlib import Path

import build_book
import build_integrated_series

ROOT = Path(__file__).resolve().parents[1]


def audit() -> dict:
    source = (ROOT / 'main.tex').read_text(encoding='utf-8')
    entries = build_integrated_series.extract_tex_entries.extract_entries(source, source_path='main.tex')['entries']
    grouped = build_integrated_series.group_source_entries(entries, 'main.tex')
    book = (ROOT / 'build/book.tex').read_text(encoding='utf-8')
    records = []
    for series, blocks in grouped.items():
        for block in blocks:
            raw = build_book.sanitize_hand_entry(block.get('raw_block', ''))
            exact = bool(raw) and raw in book
            records.append({
                'source_block_id': block['source_block_id'], 'gsc_id': series,
                'source_path': 'main.tex', 'start_line': block.get('start_line'),
                'head': block.get('head'),
                'disposition': 'raw_block_rendered' if exact else 'unresolved_requires_content_comparison',
            })
    return {'method': 'Exact comparison of sanitized source block with canonical TeX; nonmatches require review and do not establish loss.', 'records': records}


def main() -> None:
    result = audit()
    out = ROOT / 'data/derived/hand_source_preservation.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    records = result['records']
    exact = sum(r['disposition'] == 'raw_block_rendered' for r in records)
    lines = ['# Hand-authored source preservation', '', result['method'], '',
             f'- Source blocks: {len(records)}', f'- Exact sanitized blocks rendered: {exact}',
             f'- Requiring content comparison: {len(records)-exact}', '',
             '| Source block | Head | Disposition |', '| --- | --- | --- |']
    for record in records:
        heads = ', '.join(record['head'].get('characters', [])) if record['head'] else ''
        lines.append(f"| `{record['source_block_id']}` | {heads} | {record['disposition']} |")
    (ROOT / 'reports/hand_source_preservation.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
