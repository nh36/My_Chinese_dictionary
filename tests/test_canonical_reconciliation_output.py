"""Regressions against a freshly rendered canonical document."""
from pathlib import Path
from collections import defaultdict
import subprocess
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]


class CanonicalReconciliationOutputTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        dest = Path(cls.tmp.name)
        subprocess.run([
            sys.executable, str(ROOT / 'scripts/build_book.py'), '--no-compile',
            '--output-tex', str(dest / 'book.tex'),
            '--introduction-output', str(dest / 'introduction.tex'),
            '--report-out', str(dest / 'report.md'),
        ], cwd=ROOT, check=True, capture_output=True, text=True)
        cls.book = (dest / 'book.tex').read_text(encoding='utf-8')

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def entry(self, series):
        start = self.book.index('\\gsctarget{' + series + '}')
        end = self.book.find('\\gsctarget{', start + 1)
        return self.book[start:end if end >= 0 else None]

    def test_definitions_have_distinct_numbers(self):
        for series, value in [('09-15', 'leṅ₃'), ('09-16', 'leṅ₄'),
                              ('26-25', 'niy'), ('26-29', 'niy₂')]:
            self.assertIn('\\large{' + value + '}', self.entry(series))

    def test_scholarly_decisions_reach_rendering(self):
        entry = self.entry('06-13')
        for value in ('lyṅ', 'lym', '朕', '栚', 'Baxter and Sagart'):
            self.assertIn(value, entry)
        entry = self.entry('14-14')
        for value in ('𧶠', 'lok', 'historically distinguishable'):
            self.assertIn(value, entry)
        self.assertIn('śiek', self.entry('05-20'))

    def test_four_gu_additions_survive(self):
        entry = self.entry('01-01')
        for graph in ('詁', '估', '牯', '鈷'):
            self.assertIn(graph, entry)

    def test_generated_root_definitions_do_not_collide(self):
        sys.path.insert(0, str(ROOT / 'scripts'))
        import build_book
        import number_phonetic_transcriptions as numbering

        records = build_book.load_integrated_records(ROOT / 'data/entries/integrated_series')
        build_book.apply_approved_curation(records, ROOT / 'data/entries/curation')
        entries = [r['curated_entry'] for r in records if r.get('curated_entry')]
        numbering.apply_numbering(entries, integrated_records=records, preserve_candidate_rendering=True)
        definitions = defaultdict(list)
        for occurrence in numbering.iter_integrated_document_root_occurrences(entries, records):
            key = numbering.split_root_ordinal(occurrence['current_root'])
            definitions[key].append(occurrence)
        collisions = {key: values for key, values in definitions.items()
                      if len(values) > 1 and any(value['mutable'] for value in values)}
        self.assertEqual(collisions, {})
