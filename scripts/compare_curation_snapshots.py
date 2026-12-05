"""Compare accepted integrated curation with current upstream curation.

This records literal differences, not editorial judgments. JSON pointers use
array positions because some collections contain repeated graph identifiers.
"""
from __future__ import annotations

import argparse
import collections
import json
from pathlib import Path

import build_book

MISSING = object()


def differences(left, right, path=''):
    if left == right:
        return
    if isinstance(left, dict) and isinstance(right, dict):
        for key in sorted(left.keys() | right.keys()):
            yield from differences(left.get(key, MISSING), right.get(key, MISSING), path + '/' + key.replace('~', '~0').replace('/', '~1'))
    elif isinstance(left, list) and isinstance(right, list) and len(left) == len(right):
        for index, (a, b) in enumerate(zip(left, right)):
            yield from differences(a, b, path + '/' + str(index))
    else:
        yield path, left, right


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--series-dir', type=Path, default=Path('data/entries/integrated_series'))
    parser.add_argument('--curation-dir', type=Path, default=Path('data/entries/curation'))
    parser.add_argument('--output', type=Path, required=True, help='JSON Lines output; may be large')
    args = parser.parse_args()
    counts = collections.Counter()
    args.output.parent.mkdir(parents=True, exist_ok=True)
    with args.output.open('w', encoding='utf-8') as output:
        for record in build_book.load_integrated_records(args.series_dir):
            series = record['id']
            snapshot = record.get('curated_entry')
            source = args.curation_dir / (series + '.json')
            if snapshot is None or not source.exists():
                counts['not_comparable'] += 1
                continue
            counts['comparable'] += 1
            upstream = json.loads(source.read_text(encoding='utf-8'))
            any_difference = False
            for pointer, integrated_value, upstream_value in differences(snapshot, upstream):
                any_difference = True
                item = {'series_id': series, 'pointer': pointer,
                        'integrated_present': integrated_value is not MISSING,
                        'upstream_present': upstream_value is not MISSING}
                if integrated_value is not MISSING:
                    item['integrated'] = integrated_value
                if upstream_value is not MISSING:
                    item['upstream'] = upstream_value
                output.write(json.dumps(item, ensure_ascii=False, sort_keys=True) + '\n')
                counts['field_differences'] += 1
            counts['different_records'] += int(any_difference)
    print(json.dumps(counts, sort_keys=True))


if __name__ == '__main__':
    main()
