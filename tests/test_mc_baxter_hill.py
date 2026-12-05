import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from mc_baxter_hill import convert



import unittest
import subprocess
import tempfile


class BaxterHillTest(unittest.TestCase):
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
        for source, target in {'kjwanH':'kiwanH','dzyeX':'jieX','tsyin':'cin','pje':'pie','pjie':'pyie','ljiw':'lyiw','kjiw':'kyiw','gjwieng':'gyiweṅ','ngjon':'ṅiən','tsyhae':'chiae','kuwng':'kuwṅ',"'a":"・a"}.items():
            assert convert(source)['nwh'] == target


    def test_no_guessing(self):
        for value in ('a', 'unknown?', 'kjwanH / kjwanX'):
            assert convert(value)['status'] == 'unresolved'
        assert convert(None)['status'] == 'missing'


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
