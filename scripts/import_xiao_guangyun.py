#!/usr/bin/env python3
"""Preserve Xiao workbook evidence; never writes inside the public checkout."""
import argparse
import hashlib
import json
from pathlib import Path

import openpyxl

ROOT = Path(__file__).resolve().parents[1]


def export(source, output):
    source, output = Path(source).resolve(), Path(output).resolve()
    if output == ROOT or ROOT in output.parents:
        raise ValueError('Output must be outside the repository')
    output.mkdir(mode=0o700, parents=True, exist_ok=True)
    formulas = openpyxl.load_workbook(source, data_only=False)
    cached = openpyxl.load_workbook(source, data_only=True)
    manifest = {'source': source.name, 'sha256': hashlib.sha256(source.read_bytes()).hexdigest(),
                'author': 'Xiao Yike', 'version_date': '2026-12-02',
                'provenance': 'Privately supplied unpublished working dataset',
                'status': 'unreviewed evidence', 'sheets': [],
                'style_definitions': [{'font': str(formulas._fonts[st.fontId]), 'fill': str(formulas._fills[st.fillId]), 'border': str(formulas._borders[st.borderId]), 'alignment': str(formulas._alignments[st.alignmentId]), 'protection': str(formulas._protections[st.protectionId]), 'number_format_id': st.numFmtId} for st in formulas._cell_styles]}
    for sheet in formulas:
        values = cached[sheet.title]
        records = []
        for row in sheet.iter_rows():
            cells = []
            for cell in row:
                if cell.value is None and not cell.has_style:
                    continue
                cells.append({'coordinate': cell.coordinate, 'value': cell.value,
                              'cached_value': values[cell.coordinate].value,
                              'data_type': cell.data_type, 'style_id': cell.style_id,
                              'number_format': cell.number_format,
                              'comment': cell.comment.text if cell.comment else None,
                              'hyperlink': cell.hyperlink.target if cell.hyperlink else None})
            if cells:
                records.append({'row': row[0].row, 'cells': cells})
        manifest['sheets'].append({'name': sheet.title, 'max_row': sheet.max_row,
                                  'max_column': sheet.max_column,
                                  'merged_ranges': sorted(str(r) for r in sheet.merged_cells.ranges),
                                  'row_dimensions': {str(k): {'height': v.height, 'hidden': v.hidden, 'style_id': v.style_id} for k,v in sheet.row_dimensions.items()},
                                  'column_dimensions': {str(k): {'width': v.width, 'hidden': v.hidden, 'style_id': v.style_id} for k,v in sheet.column_dimensions.items()},
                                  'rows': records})
    path = output / 'xiao_workbook_preserved.json'
    with path.open('w', encoding='utf-8') as f:
        json.dump(manifest, f, ensure_ascii=False, indent=2, default=str)
        f.write('\n')
    path.chmod(0o600)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source', type=Path)
    parser.add_argument('output', type=Path)
    args = parser.parse_args()
    export(args.source, args.output)


if __name__ == '__main__':
    main()
