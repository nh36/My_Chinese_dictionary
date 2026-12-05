import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import compare_curation_snapshots as comparison


class ComparisonTests(unittest.TestCase):
    def test_missing_is_distinct_from_null_and_pointer_is_escaped(self):
        rows = list(comparison.differences({'a/b': None}, {'other': None}))
        self.assertEqual(rows[0][0], '/a~1b')
        self.assertIsNone(rows[0][1])
        self.assertIs(rows[0][2], comparison.MISSING)
        self.assertEqual(rows[1][0], '/other')

    def test_changed_length_array_is_not_guessed_into_alignment(self):
        rows = list(comparison.differences([{'character': '古'}], [{'character': '古'}, {'character': '詁'}]))
        self.assertEqual(len(rows), 1)
        self.assertEqual(rows[0][0], '')


if __name__ == '__main__':
    unittest.main()
