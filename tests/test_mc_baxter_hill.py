import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from mc_baxter_hill import convert, reverse



import unittest
import subprocess
import tempfile
import json


class BaxterHillTest(unittest.TestCase):
    def test_reverse_published_examples_and_ambiguity(self):
        rows = json.loads((Path(__file__).parent / 'fixtures' / 'hill_2023_tables_2_3.json').read_text(encoding='utf-8'))
        for row in rows:
            for source in row['baxter_printed'].split():
                forward = convert(source)
                self.assertIn(forward['normalized_baxter'], reverse(forward['nwh'])['alternatives'], source)
        self.assertEqual(reverse('yaṅ')['alternatives'], [])
        self.assertIn('yang', reverse('yiaṅ')['alternatives'])
        self.assertEqual(reverse('gywieṅ')['alternatives'], ['gjwieng'])
        self.assertEqual(reverse('dzieṅ')['alternatives'], ['dzieng', 'dzjeng'])
        self.assertEqual(reverse('not-a-syllable')['status'], 'unresolved')
    def test_tables_reextracted_by_line(self):
        path = Path(__file__).parent / 'fixtures' / 'hill_2023_tables_2_3.json'
        rows = json.loads(path.read_text(encoding='utf-8'))
        self.assertEqual(sum(len(row['baxter_printed'].split()) for row in rows), 56)
        for row in rows:
            sources = row['baxter_printed'].split()
            targets = row['hill_printed'].split()
            self.assertEqual(len(sources), len(targets), row['characters'])
            for source, target in zip(sources, targets):
                if target[-1:] in ('x', 'h'):
                    target = target[:-1] + target[-1].upper()
                self.assertEqual(convert(source, published=True)['nwh'], target, (row['location'], row['characters'], source))

    def test_preserved_earlier_converter_and_decisions(self):
        fixtures = Path(__file__).parent / 'fixtures' / 'hill_mc_20261102'
        with tempfile.TemporaryDirectory() as temporary:
            directory = Path(temporary)
            for name in ('hill_mc.py', 'test_hill_article.py'):
                (directory / name).write_bytes((fixtures / (name + '.txt')).read_bytes())
            result = subprocess.run(
                [sys.executable, str(directory / 'test_hill_article.py')],
                cwd=directory, text=True, capture_output=True, check=False,
            )
            self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
            self.assertIn('59/59 article examples reproduced', result.stdout)
            self.assertIn('71/71 total checks pass', result.stdout)

    def test_published_examples(self):
        for source, target in {'kjwanH':'kiwanH','dzyeX':'jieX','tsyin':'cin','pje':'pie','pjie':'pyie','ljiw':'lyiw','kjiw':'kyiw','gjwieng':'gywieṅ','yang':'yaṅ','ngjon':'ṅiən','tsyhae':'chiae','kuwng':'kuwṅ',"'a":"・a"}.items():
            assert convert(source, published=True)['nwh'] == target

    def test_working_initial_y_keeps_division(self):
        result = convert('yengX')
        self.assertEqual(result['nwh'], 'yieṅX')
        self.assertEqual(result['syllable'], dict(initial='y', division=3, rounding=False,
                                                 chongniu_rank=None, nucleus='e', coda='ṅ', tone='X'))
        self.assertEqual(convert('yuwng')['nwh'], 'yiuwṅ')
        self.assertEqual(convert('ywien')['nwh'], 'yiwien')


    def test_no_guessing(self):
        for value in ('a', 'unknown?', 'kjwanH / kjwanX', 'kj', 'kjw', 'kww', 'katX', 'swrit', 'thegX', 'p'):
            assert convert(value)['status'] == 'unresolved'
        assert convert(None)['status'] == 'missing'

    def test_historical_vowel_spellings_share_a_category(self):
        for older, newer in [('kæ', 'kae'), ('kɛ', 'kea'), ('kɨ', 'k+')]:
            self.assertEqual(convert(older)['syllable'], convert(newer)['syllable'])


    def test_hill_2023_published_examples(self):
        """Tables 2–3 and section 3; lowercase tone letters normalize to uppercase."""
        pairs = '\nngax ṅax | tsyhae chiae | kj+jh kiɨyh | kuwng kuwṅ | maex maex | duwng duwṅ\nsijh siyh | muwx muwx | luwng luwṅ | kaeh kaeh | ngjon ṅiən | dzu dzu | tuwng tuwṅ\nluw luw | kwan kwan | ngaewk ṅaewk | dzinx dzinx | tsyhwen chiwen\nhwengx ḫweṅx | duwngh duwṅh | deng deṅ | khoj khəy | ngaenh ṅaenh | yinx yinx\ndzrjuw dẓiuw | sim sim | khjoh khiəh | srean ṣean | haem ḫaem | xawh hawh\nngjwot ṅiwət | loj ləy | hjun ḫiun | kean kean | ljen lien | haeh ḫaeh | thap thap\nthen then | dzyangh jiaṅh | tsjep tsiep | haeng ḫaeṅ | pwoj pwəy | tswijh tswiyh\nhuwx ḫuwx | ljang liaṅ | pjuwng piuwṅ | khix khix | tsyhwe chiwe | nyin ñin\nmjux miux | zjuwh ziuwh | hwoj ḫwəy\nkjwanH kiwanH | dzyeX jieX | tsyin cin | ljiw lyiw | kjiw kyiw | pje pie | pjie pyie\n'
        for item in pairs.replace("\n", "|").split("|"):
            if not item.strip():
                continue
            source, expected = item.split()
            if expected[-1] in "xh":
                expected = expected[:-1] + expected[-1].upper()
            assert convert(source)["nwh"] == expected, source
