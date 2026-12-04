import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
from mc_baxter_hill import convert


def test_published_examples():
    for source, target in {'kjwanH':'kiwanH','dzyeX':'jieX','tsyin':'cin','pje':'pie','pjie':'pyie','ljiw':'lyiw','kjiw':'kyiw','gjwieng':'gyiweṅ','ngjon':'ṅiən','tsyhae':'chiae','kuwng':'kuwṅ',"'a":"・a"}.items():
        assert convert(source)['nwh'] == target


def test_no_guessing():
    for value in ('a', 'unknown?', 'kjwanH / kjwanX'):
        assert convert(value)['status'] == 'unresolved'
    assert convert(None)['status'] == 'missing'
