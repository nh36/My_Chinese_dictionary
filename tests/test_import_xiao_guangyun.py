import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

import openpyxl

spec = importlib.util.spec_from_file_location('xiao', Path(__file__).resolve().parents[1] / 'scripts/import_xiao_guangyun.py')
xiao = importlib.util.module_from_spec(spec)
spec.loader.exec_module(xiao)


class PreservationTest(unittest.TestCase):
    def test_synthetic_workbook(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            book = openpyxl.Workbook()
            sheet = book.active
            sheet.title = '合成'
            sheet['A1'] = '𠍀#字'
            sheet['B1'] = '=1+2'
            sheet.merge_cells('A2:A3')
            book.create_sheet('第二')
            source = tmp / 'source.xlsx'
            book.save(source)
            xiao.export(source, tmp / 'out')
            result = json.loads((tmp / 'out/xiao_workbook_preserved.json').read_text())
            self.assertEqual(result['sheets'][0]['merged_ranges'], ['A2:A3'])
            cells = result['sheets'][0]['rows'][0]['cells']
            self.assertEqual(cells[0]['value'], '𠍀#字')
            self.assertEqual(cells[1]['value'], '=1+2')
            self.assertEqual(len(result['sheets']), 2)

    def test_reject_repository_output(self):
        with self.assertRaises(ValueError):
            xiao.export('unused.xlsx', xiao.ROOT / 'private')


if __name__ == '__main__':
    unittest.main()
