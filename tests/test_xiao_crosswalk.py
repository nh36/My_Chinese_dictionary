import importlib.util
import json
import tempfile
import unittest
from unittest import mock
from pathlib import Path

spec = importlib.util.spec_from_file_location('xiao_crosswalk', Path(__file__).resolve().parents[1] / 'scripts/build_xiao_crosswalk.py')
x = importlib.util.module_from_spec(spec)
spec.loader.exec_module(x)


class CrosswalkTest(unittest.TestCase):
    def test_category_comparison_handles_variants_and_rejects_unknown(self):
        self.assertTrue(x.same_baxter_category('kæ', 'kae'))
        self.assertTrue(x.same_baxter_category('ngax', 'ngaX'))
        self.assertFalse(x.same_baxter_category('kaX', 'kaH'))
        self.assertFalse(x.same_baxter_category('kj', 'kj'))

    def test_graph_markers_and_non_bmp(self):
        p = x.parse_graphs('字#𠍀##')
        self.assertEqual([(o['graph'], o['offset'], o['following_markers']) for o in p['occurrences']], [('字', 0, [1]), ('𠍀', 2, [3, 4])])
        self.assertEqual(p['markers'], [1, 3, 4])

    def test_quarantines_ambiguous_construction(self):
        p = x.parse_graphs('字＜別＞')
        self.assertEqual(p['occurrences'], [])
        self.assertEqual(p['raw'], '字＜別＞')
        self.assertEqual(p['status'], 'awaiting manuscript')

    def test_mc_unique_ambiguous_and_unknown(self):
        rows = [{'normalized_mc_bs':'ka', 'normalized_mc_nwh':'ka', 'source_row_number':'2'}, {'normalized_mc_bs':'ku', 'normalized_mc_nwh':'ku', 'source_row_number':'3'}, {'normalized_mc_bs':'ku', 'normalized_mc_nwh':'kə', 'source_row_number':'4'}]
        idx = x.build_mc_index(rows)
        self.assertEqual(x.convert_mc(' ka ', idx)['nwh'], 'ka')
        self.assertIsNone(x.convert_mc('ku', idx)['nwh'])
        self.assertEqual(x.convert_mc('ku', idx)['status'], 'ambiguous')
        self.assertEqual(x.convert_mc('no', idx)['status'], 'unmapped')

    def test_footnotes_do_not_create_entries(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/'e.json'
            p.write_text(json.dumps({'entries':[{'id':'01-01','start_line':10,'head':{'characters':['古']}, 'raw_block':'\\paragraph{古}\n古 \\footnote{引文{旁}字}\n\\textit{kuX};\n姑\n\\textit{ku};'}]},ensure_ascii=False))
            hand,series=x.hand_entries(p)
            self.assertIn('古',hand)
            self.assertIn('姑',series['01-01'])
            self.assertNotIn('旁',hand)
            self.assertNotIn('字',hand)

    def test_sheet_links_and_discrepancy_preserve_both_sides(self):
        def c(coord, value):
            return {'coordinate':coord, 'value':value, 'cached_value':value, 'data_type':'s'}
        sheet1={'name':'source','max_row':3,'merged_ranges':[], 'rows':[{'row':3,'cells':[c('A3', 7),c('C3','古'),c('N3','古#')]}]}
        sheet2={'name':'analysis','max_row':4,'merged_ranges':[], 'rows':[{'row':3,'cells':[c('A3', 1),c('C3','姑'),c('Q3','古#'),c('R3',7)]},{'row':4,'cells':[c('A4',2),c('C4','示')]}]}
        records,audit=x.import_records({'sheets':[sheet1,sheet2]})
        self.assertEqual(audit['linked_records'],1)
        self.assertEqual(audit['head_only_rows'],[4])
        self.assertEqual(records[0]['source_row'],3)
        self.assertEqual([(d['source'],d['analysis']) for d in audit['discrepancies'] if d['field']=='head'], [('古','姑')])

    def test_only_actual_merged_cells_resolve(self):
        export={'sheets':[{'name':'one','max_row':4,'merged_ranges':['A3:A4'],'rows':[{'row':3,'cells':[{'coordinate':'A3','value':'古','data_type':'s'}]}]}]}
        sheets=x.sheets_from_export(export)
        self.assertEqual(x.cell(sheets,'one',1,4)['value'],'古')
        self.assertIsNone(x.cell(sheets,'one',2,4)['value'])
        self.assertEqual(x.cell(sheets,'one',1,4)['anchor'],'A3')


class CrosswalkRegressionTest(unittest.TestCase):
    def test_generated_book_index_uses_visible_entries_not_footnotes(self):
        with tempfile.TemporaryDirectory() as directory:
            self._check_generated_book(Path(directory))

    def _check_generated_book(self, tmp_path):
        book = tmp_path / 'book.tex'
        book.write_text(r'''\gsctarget{03-12}
    \paragraph{\textoversetlarge{03-12}{\huge{庚}}}
    \item {\Large{康}} \textit{khaṅ};
    \footnote{不 is quoted here.}
    \gsctarget{18-01}
    \paragraph{\textoversetlarge{18-01}{\huge{可}}}
    ''', encoding='utf-8')
        graphs, series = x.canonical_entries(book)
        assert {'庚', '康'} <= series['03-12']
        assert '不' not in graphs
        assert '可' in series['18-01']


    def test_integrated_inventory_matches_book_and_includes_generated_entry(self):
        root = Path(__file__).resolve().parents[1]
        import build_book
        with mock.patch.object(build_book, 'apply_effective_editorial_state',
                               wraps=build_book.apply_effective_editorial_state) as apply_state:
            model, model_series = x.integrated_entries(root / "data/entries/integrated_series")
        apply_state.assert_called_once()
        book, book_series = x.canonical_entries(root / "build/book.tex")
        hand, _ = x.hand_entries(root / "data/current_tex_entries.json")
        assert "醵" not in hand
        assert any(e["gsc_id"] == "01-09" and e["kind"] == "visible_graph" for e in model["醵"])
        assert set(model) == set(book)
        assert model_series == book_series


    def test_comment_does_not_assign_reading_to_a_graph(self):
        entries = [{"id": "01-01", "start_line": 1, "head": {"characters": []},
                    "raw_block": "字\n%旁\n\\textit{kuX}"}]
        evidence, _ = x.index_entries(entries)
        assert "旁" not in evidence
        assert any(v.get("mc_nwh_raw") == "kuX" for v in evidence["字"])


    def test_coverage_gap_overlap_does_not_assign_a_series(self):
        occurrences = [
            {'graph': '甲', 'xiao_row': 3, 'series_head': '甲', 'domain': 'A',
             'mc': {'original': 'kaeX'}, 'graph_coverage': {'canonical_generated': False}},
            {'graph': '乙', 'xiao_row': 4, 'series_head': '甲', 'domain': 'A',
             'mc': {'original': 'qit'}, 'graph_coverage': {'canonical_generated': True},
             'canonical_reading_status': 'unmatched_or_unparsed_requires_review'},
        ]
        groups = [{'head': '甲', 'domain': 'A', 'dictionary_candidates': [{'gsc_id': '01-01'}]}]
        result = x.coverage_gaps(occurrences, groups)
        assert result['missing_graphs'][0]['series_assignment'] == 'unverified_overlap_only'
        assert result['missing_graphs'][0]['overlapping_gsc_ids'] == ['01-01']
        assert result['present_graph_readings_requiring_review'][0]['graph'] == '乙'


if __name__ == "__main__":
    unittest.main()
