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
        path = ROOT / f'data/entries/canonical_curation/{series}.json'
        curation = json.loads(path.read_text(encoding='utf-8')) if path.is_file() else {}
        for block in blocks:
            raw = build_book.sanitize_hand_entry(block.get('raw_block', ''))
            decisions = [d for d in curation.get('inherited_reading_decisions', [])
                         if d.get('status') == 'approved' and d['source_block_id'] == block['source_block_id']]
            disposition = 'unresolved_requires_content_comparison'
            if decisions:
                try:
                    revised = build_book.render_curated_series.revise_inherited_readings(raw, decisions)
                except ValueError:
                    revised = ''
                if revised and revised in book:
                    disposition = 'raw_block_rendered_with_reading_decisions'
            elif raw and raw in book:
                disposition = 'raw_block_rendered'
            record = {
                'source_block_id': block['source_block_id'], 'gsc_id': series,
                'source_path': 'main.tex', 'start_line': block.get('start_line'),
                'head': block.get('head'),
                'disposition': disposition,
            }
            if decisions:
                record['inherited_reading_decision_ids'] = [d['id'] for d in decisions]
            records.append(record)
    return {'method': 'Exact comparison with canonical TeX after sanitizing each source block and applying any approved reading decisions.', 'records': records}


def main() -> None:
    result = audit()
    out = ROOT / 'data/derived/hand_source_preservation.json'
    out.write_text(json.dumps(result, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
    records = result['records']
    exact = sum(r['disposition'] == 'raw_block_rendered' for r in records)
    revised = sum(r['disposition'] == 'raw_block_rendered_with_reading_decisions' for r in records)
    lines = ['# Hand-authored source preservation', '', result['method'], '',
             f'- Source blocks: {len(records)}', f'- Exact sanitized blocks rendered: {exact}',
             f'- Blocks rendered with approved reading decisions: {revised}',
             f'- Requiring content comparison: {len(records)-exact-revised}', '',
             '| Source block | Head | Disposition |', '| --- | --- | --- |']
    for record in records:
        heads = ', '.join(record['head'].get('characters', [])) if record['head'] else ''
        lines.append(f"| `{record['source_block_id']}` | {heads} | {record['disposition']} |")
    (ROOT / 'reports/hand_source_preservation.md').write_text('\n'.join(lines) + '\n', encoding='utf-8')


if __name__ == '__main__':
    main()
