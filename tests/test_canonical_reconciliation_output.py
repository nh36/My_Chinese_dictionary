"""Regressions against a freshly rendered canonical document."""
from pathlib import Path
from collections import defaultdict
import re
import subprocess
import sys
import tempfile
import unittest
import json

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

    def test_rare_stop_reading_is_under_its_single_heading(self):
        body = self.entry('26-28').split(r'\par ', 1)[0]
        head = body.split('\n秭', 1)[0]
        self.assertIn(r'\huge{𠂔}', head)
        self.assertIn(r'\textit{tṣiyX} ‘stop’', head)
        self.assertEqual(body.count('𠂔'), 1)

    def test_xi_tarry_stays_in_the_existing_placement(self):
        body = self.entry('26-16')
        self.assertIn(r'\huge{屖}', body)
        self.assertIn(r'\textit{sey} ‘tarry, as in 瓠屖’', body)
        self.assertNotIn(r'\gsctarget{26-32}', self.book)

    def test_definitions_have_distinct_numbers(self):
        for series, value in [('09-15', 'leṅ₃'), ('09-16', 'leṅ₄'),
                              ('26-25', 'niy'), ('26-29', 'niy₂')]:
            self.assertIn('\\large{' + value + '}', self.entry(series))

    def test_chapter_26_distinguishes_direct_compounds_and_reading_witnesses(self):
        hairpin = self.entry('26-01').split(r'\par ', 1)[0]
        self.assertRegex(hairpin, r'\n䗗\n[^\n]+\n\\textit\{key\} ‘a firefly’')
        self.assertNotIn('\n枅\n', hairpin)
        divination = self.entry('26-02').split(r'\par ', 1)[0]
        self.assertIn(r'\textit{kheyX} ‘consult divination’', divination.split('\n乩\n')[0])
        self.assertIn(r'\textit{leyX} ‘tread, as in treading on frost’', self.entry('26-22'))
        self.assertRegex(self.entry('26-36'), r'\n獅\n[^\n]+\n\\textit\{ṣiy\} ‘a dog bearing two pups')

    def test_chapters_27_and_28_keep_exact_compounds_at_separate_cuts(self):
        kai = self.entry('27-01').split(r'\par ', 1)[0]
        self.assertRegex(kai, r'\n𥳐\n[^\n]+\n\\textit\{khienX\} ‘a household register')
        fat = self.entry('27-11').split(r'\par ', 1)[0]
        self.assertRegex(fat, r'\n萉\n[^\n]+\n\\textit\{biɨyH\} ‘a hemp-like plant')
        self.assertIn(r'\textit{piɨyX} ‘a kind of stink bug', fat.split('\n蜰\n')[1])
        self.assertNotIn(r'\textit{biɨyH}', fat.split('\n蜰\n')[1])
        diverge = self.entry('28-07')
        self.assertRegex(diverge, r'\n㔞\n[^\n]+\n\\textit\{khweay\} ‘strong')
        self.assertRegex(diverge, r'\n䓙\n[^\n]+\n\\textit\{khwea\} ‘mixed')

    def test_rising_lei_retains_the_definition_of_its_witness(self):
        body = self.entry('28-15').split(r'\item {\Large{累}}', 1)[1].split(r'\par ', 1)[0]
        self.assertIn(r'\textit{liweX} ‘pile up; also a small weight, as for preceding 絫’', body)
        self.assertIn(r'\textit{liweH} ‘implicate or punish by association’', body)

    def test_restored_stroke_and_projection_have_independent_headings(self):
        stroke = self.entry('30-15')
        self.assertIn(r'\huge{乀}', stroke)
        self.assertIn(r'\textit{phiut} ‘a stroke described as bending to the left’', stroke)
        projection = self.entry('31-13')
        self.assertIn(r'\huge{凸}', projection)
        self.assertIn(r'\textit{dwət} ‘protrude’', projection)
        self.assertIn(r'\textit{det} ‘rise high or stand out’', projection)
        self.assertIn(r'\gsclink{31-12}', projection)

    def test_jia_distinguishes_the_lined_garment_from_the_collar(self):
        body = self.entry('37-01').split('\n袷', 1)[1].split('\n給', 1)[0]
        self.assertIn(r'\textit{keap} ‘a lined garment without padding’', body)
        self.assertIn(r'\textit{kiaep} ‘a garment collar, as for preceding 衱’', body)

    def test_skullcap_keeps_both_attested_cuts_under_its_rare_heading(self):
        body = self.entry('36-28').split(r'\par ', 1)[0]
        self.assertIn(r'\huge{𡕢}', body)
        self.assertIn(r'\textit{miemX} ‘the skullcap’', body)
        self.assertIn(r'\textit{miəmX} ‘the skullcap’', body)

    def test_self_nose_and_ji_keep_their_own_printed_tables(self):
        body = self.entry('26-30')
        self_part = body.split(r'\par ', 1)[0]
        self.assertIn(r'\textit{dziyH} ‘from, by, or follow', self_part)
        self.assertNotIn('\n䫁\n', self_part)
        self.assertNotIn('\n洎\n', self_part)
        self.assertIn('荒內 with 休市 and 胡對 with 胡市', body)
        nose = self.entry('29-40').split(r'\par ', 1)[0]
        self.assertRegex(nose, r'\n䫁\n[^\n]+\n\\textit\{byiyH\} ‘a first-born child’')
        ji = self.entry('30-04')
        self.assertIn(r'\textit{kiyH} ‘broth or cooking liquid’', ji)
        self.assertRegex(ji, r'\n郋\n[^\n]+\n\\textit\{hey\} ‘a village name’')
        self.assertIn('\n𣽍\n', ji.split(r'\item {\Large{臮}}', 1)[1])

    def test_chapter_29_distinguishes_later_and_exact_reading_witnesses(self):
        arrive = self.entry('29-04').split('\n艐\n', 1)[0]
        self.assertIn(r'\textit{keayH} ‘arrive; come to rest', arrive)
        self.assertIn(r'\textit{keat} ‘arrive’', arrive)
        tree = self.entry('29-37').split('\n𣘥\n', 1)[1].split(r'\par ', 1)[0]
        for reading in ('beyH', 'peyH'):
            self.assertIn(r'\textit{' + reading + '} ‘a kind of tree’', tree)
        duck = self.entry('29-38').split(r'\par ', 1)[0]
        self.assertRegex(duck, r'\n鴄\n[^\n]+\n\\textit\{phyit\} ‘a bird; a duck in the Yupian')
        self.assertNotIn('\n鵯\n', duck)

    def test_chapters_30_and_31_separate_exact_compounds_and_textual_variants(self):
        jia = self.entry('30-05').split(r'\par ', 1)[0]
        self.assertRegex(jia, r'\n嘎\n[^\n]+\n\\textit\{keat\} ‘the sound of a bird')
        self.assertRegex(jia, r'\n𢧖\n[^\n]+\n\\textit\{ṭaet\} ‘good or fine’')
        yi = self.entry('30-07').split(r'\par ', 1)[0]
        self.assertRegex(yi, r'\n𦨇\n[^\n]+\n\\textit\{ṅiɨt\} ‘a boat underway’')
        kuai = self.entry('31-03')
        self.assertIn('Guangyun citation gives 由, while the received Liji writes 塊', kuai)

    def test_chapter_32_restores_yin_and_keeps_independent_compound_readings(self):
        yin = self.entry('32-25').split(r'\par ', 1)[0]
        self.assertIn(r'\huge{尹}', yin)
        self.assertNotIn('覦', yin)
        self.assertRegex(yin, r'\n䪳\n[^\n]+\n\\textit\{yiwinX\} ‘a slanting face’')
        self.assertRegex(yin, r'\n𨊼\n[^\n]+\n\\textit\{ḫwenX\}')
        jin = self.entry('32-30').split(r'\par ', 1)[0]
        self.assertRegex(jin, r'\n璡\n[^\n]+\n\\textit\{tsin\}[^;\n]+;\n\\textit\{tsinH\}')
        self.assertRegex(jin, r'\n𥳟\n[^\n]+\n\\textit\{tsienX\} ‘a kind of bamboo’')

    def test_chapter_33_preserves_corrected_printed_graphs_and_exact_cuts(self):
        cup = self.entry('33-04').split(r'\par ', 1)[0]
        self.assertIn(r'\huge{巹}', cup)
        self.assertNotIn('𢀷', cup)
        self.assertRegex(cup, r'\n𧯷\n[^\n]+\n\\textit\{kiɨnX\}')
        zhen = self.entry('33-14').split(r'\par ', 1)[0]
        self.assertIn(r'\huge{甄}', zhen)
        self.assertNotIn('憖', zhen)
        self.assertRegex(zhen, r'\n籈\n[^\n]+\n\\textit\{cin\}[^;\n]+;\n\\textit\{kyien\}')

    def test_chapter_33_preserves_independent_water_rice_and_sack_cuts(self):
        manure = self.entry('33-32').split(r'\par ', 1)[0]
        self.assertRegex(manure, r'\n瀵\n[^\n]+\n\\textit\{phiunH\}[^;\n]+;\n\\textit\{piunH\}')
        self.assertRegex(manure, r'\n䆏\n[^\n]+\n\\textit\{biɨyX\}[^;\n]+;\n\\textit\{biɨyH\}')
        spread = self.entry('33-33').split(r'\par ', 1)[0]
        self.assertRegex(spread, r'\n𢅯\n[^\n]+\n\\textit\{biunX\}[^;\n]+;\n\\textit\{biunH\}')
        self.assertRegex(spread, r'\n𢤬\n[^\n]+\n\\textit\{biunX\}')

    def test_chapter_34_separates_fish_mound_and_palace_witnesses(self):
        fish = self.entry('34-03').split(r'\par ', 1)[0]
        self.assertIn(r'\textit{kwənX} ‘a fish;', fish)
        self.assertNotIn(r'\textit{kwən}', fish)
        self.assertRegex(fish, r'\n䧰\n[^\n]+\n\\textit\{hwənX\} ‘a large mound’')
        palace = self.entry('34-08').split(r'\par ', 1)[0]
        self.assertIn(r'\huge{壼}', palace)
        self.assertRegex(palace, r'\n𡈋\n[^\n]+\n\\textit\{khwənX\}')

    def test_chapter_35_separates_crossing_blood_and_rubbing_readings(self):
        crossing = self.entry('35-06').split(r'\par ', 1)[0]
        self.assertIn(r'\textit{jiep} ‘cross on foot', crossing)
        self.assertIn(r'\textit{tep} ‘of blood, flow;', crossing)
        tiles = self.entry('35-07').split(r'\par ', 1)[0]
        self.assertRegex(tiles, r'\n搨\n[^\n]+\n\\textit\{tap\} ‘strike[^\n]+\n\\textit\{thop\} ‘take a rubbing')
        self.assertRegex(tiles, r'\n蹋\n[^\n]+\n\\textit\{dap\} ‘tread or trample')

    def test_chapter_36_preserves_printed_beauty_head_and_distinct_metal_cuts(self):
        beauty = self.entry('36-13').split(r'\par ', 1)[0]
        self.assertIn(r'\huge{豔}', beauty)
        self.assertRegex(beauty, r'\n豓\n[^\n]+\n\\textit\{yiemH\} ‘beautiful, a spelling of 豔')
        metal = self.entry('36-16').split(r'\par ', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)\}', metal.split('\n甜\n', 1)[0]),
                         ['siem', 'themX', 'kwat'])
        self.assertRegex(metal, r'\\item \{\\Large\{懖\}\}[^\n]*\n[^\n]+\n[^\n]+\n𦗾\n')

    def test_chapter_37_separates_wet_river_and_attendance_witnesses(self):
        wet = self.entry('37-13').split(r'\par ', 1)[0]
        self.assertIn(r'\textit{śip} ‘wet or moisten', wet)
        self.assertIn(r'\textit{thəp} ‘a river in Pingyuan', wet)
        self.assertNotIn(r'\textit{thəp}', self.entry('37-14').split(r'\par ', 1)[0])
        stand = self.entry('37-15').split(r'\par ', 1)[0]
        position = stand.split(r'\item {\Large{位}}', 1)[1]
        self.assertIn(r'\textit{hwiyH} ‘position or rank', position)
        water = position.split(r'\item {\Large{涖}}', 1)[1]
        self.assertIn(r'\textit{leyH} ‘run dry or be exhausted’', water)
        self.assertLess(water.index('\n蒞\t'), water.index(r'\end{itemize}'))

    def test_chapter_37_keeps_gathering_and_mixing_graph_branches(self):
        body = self.entry('37-20').split(r'\par ', 1)[0]
        self.assertRegex(body, r'\n鏶\n[^\n]+\n\\textit\{dzip\} [^\n]+\n\\textit\{tshiep\}')
        gather, mix = body.split(r'\item {\Large{雜}}', 1)
        self.assertRegex(gather, r'\n磼\n[^\n]+\n\\textit\{dzəp\}')
        self.assertRegex(mix, r'\n䕹\n[^\n]+\n\\textit\{dzəp\} [^\n]+\n\\textit\{dzep\}')

    def test_chapter_38_distinguishes_the_xun_measure_from_heating(self):
        body = self.entry('38-17').split(r'\par ', 1)[0]
        self.assertRegex(body, r"\n\\textit\{zim\} [^\n]+fathom measure[^\n]+\n𢒫")
        self.assertRegex(body, r"\n燖\n[^\n]+\n\\textit\{ziem\} [^\n]+heat meat")
        self.assertRegex(body, r"\n撏\n[^\n]+\n\\textit\{zim\} [^\n]+\n\\textit\{dzəm\} [^\n]+\n\\textit\{jiem\}")

    def test_chapter_38_keeps_both_lin_readings_with_nested_derivatives(self):
        body = self.entry('38-20').split(r'\par ', 1)[0]
        branch = body.split(r'\item {\Large{臨}}', 1)[1]
        branch, rest = branch.split(r'\end{itemize}', 1)
        self.assertRegex(branch, r'\n\\textit\{lim\} [^\n]+\n\\textit\{limH\} [^\n]+mourning')
        self.assertRegex(branch, r'\n瀶\n[^\n]+\n\\textit\{lim\} [^\n]+water emerging')
        self.assertRegex(branch, r'\n𠐼\n[^\n]+\n\\textit\{limH\} [^\n]+incline')
        self.assertFalse(rest.strip())

    def test_pian_keeps_both_witnesses_without_relocating_the_bridle_graph(self):
        body, commentary = self.entry('23-24').split(r'\par ', 1)
        self.assertRegex(body, r"\n\\textit\{phenH\} [^\n]+\n\\textit\{phanH\} [^\n]+half of a pair")
        self.assertNotIn('\n㸤\n', body)
        self.assertIn(r'㸤 at \gsclink{23-28}', commentary)
        self.assertRegex(self.entry('23-28'), r'\n㸤\n[^\n]+\n\\textit\{phenH\} [^\n]+bridle strap')

    def test_printed_reed_shape_does_not_replace_the_exact_owl_head(self):
        body, commentary = self.entry('25-08').split(r'\par ', 1)
        self.assertIn(r'\huge{雈}', body)
        self.assertRegex(body, r"\n\\textit\{ḫwan\} [^\n]+an owl")
        self.assertNotIn('萑', body)
        self.assertIn('職追 plant head 萑', commentary)
        self.assertIn('separate reed head 𦻃', commentary)

    def test_gu_keeps_the_inherited_reading_and_two_distinct_later_cuts(self):
        body = self.entry('01-04').split(r'\par ', 1)[0]
        self.assertRegex(body, r"\n\\textit\{kuX\} [^\n]+hexagram name[^\n]+%kuX\t0052a")
        self.assertRegex(body, r"\n\\textit\{kuH\} [^\n]+poisoning")
        self.assertRegex(body, r"\n\\textit\{yaeX\} [^\n]+interchangeably with 冶")

    def test_che_has_two_exact_vehicle_readings_and_a_separate_shell_word(self):
        body = self.entry('01-10').split(r'\par ', 1)[0]
        head, rest = body.split('\n庫', 1)
        self.assertEqual(re.findall(r'\\textit\{([^}]+)\}', head), ['kiə', 'chiae'])
        shell = rest.split('\n硨\n', 1)[1]
        self.assertIn(r'\textit{chiae} ‘in 硨磲, a shell substance’', shell)

    def test_jia_keeps_both_readings_of_the_cloth_graph(self):
        body = self.entry('01-11').split(r'\par ', 1)[0]
        cloth = body.split('\n幏\n', 1)[1]
        self.assertIn(r'\textit{kae} ‘a textile of the southern commandery', cloth)
        self.assertIn(r'\textit{kaeH} ‘a textile used as 賨 cloth’', cloth)

    def test_wu_and_wu_separate_place_name_from_pronoun_and_call_from_bank(self):
        five = self.entry('01-29')
        pronoun = five.split(r'\item {\Large{吾}}', 1)[1].split('\n悟', 1)[0]
        self.assertIn(r'\textit{ṅu} ‘I or my', pronoun)
        self.assertIn(r'\textit{ṅae} ‘in 允吾', pronoun)
        noon = self.entry('01-30').split(r'\par ', 1)[0]
        assent, bank = noon.split(r'\item {\Large{許}}', 1)[1].split('\n滸', 1)
        self.assertIn(r'\textit{huX} ‘the sound of exertion, in 許許’', assent)
        self.assertIn(r'\textit{huX} ‘the bank of a body of water’', bank)

    def test_fish_subgroup_and_two_horse_entries_keep_their_own_glosses(self):
        fish = self.entry('01-31').split(r'\par ', 1)[0]
        fishing, recovery = fish.split(r'\item {\Large{穌}}', 1)
        self.assertIn(r'\textit{ṅiə} ‘fish, also in the expression fishing and hunting’', fishing)
        self.assertIn(r'\textit{su} ‘rest, recover or come back to life’', recovery)
        keeper = self.entry('01-32').split(r'\par ', 1)[0]
        self.assertIn(r'\textit{ṅiəH},', keeper)
        self.assertIn(r'\textit{ṅiəX} ‘keep horses; also a surname’', keeper)
        driver = self.entry('01-33').split(r'\par ', 1)[0]
        self.assertIn(r'\textit{ṅiəH} ‘drive or control horses’', driver)

    def test_tooth_keeps_the_second_inherited_heading_and_corrects_ye(self):
        tooth = self.entry('01-34')
        first, lift = tooth.split(r'\huge{舉}', 1)
        particle = first.split('\n耶', 1)[1].split('\n衺', 1)[0]
        self.assertIn(r'\textit{yae} ‘a question particle; a spelling of 邪’', particle)
        self.assertNotIn(r'\textit{yiae}', particle)
        self.assertIn(r'\textit{kiəX} ‘lift, raise or set in motion', lift)
        self.assertIn(r'\gsclink{01-45}', lift)

    def test_wu_distinguishes_entertainment_and_deer_readings(self):
        wu = self.entry('01-35')
        amusement, deer = wu.split('\n娛', 1)[1].split('\n麌', 1)
        self.assertEqual(re.findall(r'\\textit\{([^}]+)\}', amusement), ['ṅiu', 'ṅuH'])
        deer = deer.split(r'\begin{itemize}', 1)[0]
        self.assertIn(r'\textit{ṅiuX} ‘a stag', deer)
        self.assertIn(r'\textit{ṅu} ‘a female deer’', deer)

    def test_tu_places_the_inherited_altar_reading_under_the_correct_graph(self):
        soil = self.entry('01-36')
        wood, altar = soil.split('\n杜', 1)[1].split('\n社', 1)
        self.assertIn(r'\textit{duX} ‘a pear-like tree', wood)
        self.assertNotIn(r'\textit{jiaeX}', wood)
        self.assertIn(r'\textit{jiaeX} ‘the altar or god of the soil, in 社稷’', altar)
        spit = soil.split('\n吐', 1)[1].split('\n徒', 1)[0]
        self.assertIn(r'\textit{thuH} ‘vomit’', spit)
        self.assertIn(r'\textit{thuX} ‘spit or expel from the mouth’', spit)

    def test_zhe_keeps_the_two_rare_graph_witnesses_and_the_tool_gloss(self):
        body = self.entry('01-38').split(r'\par ', 1)[0]
        feather = body.split('U+26465.png', 1)[1].split('\n陼', 1)[0]
        self.assertIn(r'\textit{cəH} ‘rise in flight or soar, a variant of 翥’', feather)
        tool = body.split('U+230C8.png', 1)[1].split(r'\item {\Large{諸}}', 1)[0]
        self.assertIn(r'\textit{ṭiak} ‘a mattock, also written 鐯’', tool)
        self.assertNotIn('put on clothing', tool)

    def test_ning_preserves_both_space_readings_apart_from_storage(self):
        body = self.entry('01-39').split(r'\par ', 1)[0]
        space = body.split('\n佇', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)\}', space), ['ḍiə', 'ḍiəX'])
        storage = body.split('\n貯', 1)[1]
        self.assertIn(r'\textit{ṭiəX} ‘accumulate or store’', storage)

    def test_tree_and_pestle_keep_separately_sourced_readings(self):
        tree, commentary = self.entry('01-40').split(r'\par ', 1)
        self.assertIn(r'\textit{ṭhiə} ‘ailanthus or tree of heaven’', tree)
        self.assertIn('㯉 at 丑居', commentary)
        self.assertIn('樗 at 抽居', commentary)
        pestle = self.entry('01-41')
        self.assertIn(r'\textit{chiəX} ‘a pestle, in 杵臼’', pestle)
        self.assertIn(r'\gsclink{01-30}', pestle)

    def test_yu_separates_water_names_and_mud_and_corrects_xu_notation(self):
        body = self.entry('01-42')
        river, mud = body.split(r'\item {\Large{涂}}', 1)[1].split('\n塗', 1)
        self.assertIn(r'\textit{ḍiə} ‘a river in Tangyi’', river)
        self.assertIn(r'\textit{ḍae} ‘plaster or smear’', mud.split(r'\item {\Large{除}}', 1)[0])
        slow = body.split('\n徐', 1)[1].split(r'\par ', 1)[0]
        self.assertIn(r'\textit{ziə} ‘walk slowly or unhurriedly', slow)
        self.assertNotIn(r'\textit{zjo}', slow)

    def test_rabbit_witnesses_keep_the_place_and_plant_readings_separate(self):
        inherited = self.entry('01-44')
        printed = self.entry('01-46')
        for witness in (inherited, printed):
            body = witness.split(r'\par ', 1)[0]
            self.assertIn(r'\textit{du} ‘in 菟丘, a place name’', body)
            self.assertIn(r'\textit{thuH} ‘dodder, in 菟絲', body)
        self.assertIn(r'K. 83n 埜', inherited)
        self.assertIn(r'\gsclink{01-43}', inherited)
        self.assertIn(r'\gsclink{01-44}', printed)

    def test_lift_keeps_the_level_and_rising_witnesses_distinct(self):
        body, commentary = self.entry('01-45').split(r'\par ', 1)
        level, rest = body.split(r'{\Large{與}}', 1)
        self.assertIn(r'\textit{yiə} ‘lift together’', level)
        self.assertIn(r'\textit{yiəX};', level)
        self.assertNotIn('xxx', rest)
        self.assertNotIn('yyy', rest)
        self.assertIn(r'\textit{kiəX} ‘lift, raise or set in motion', rest.split('\n舉', 1)[1])
        self.assertIn('the level 擧 entry', commentary)

    def test_xie_and_she_keep_reading_specific_glosses(self):
        xie = self.entry('01-47')
        self.assertIn(r'\textit{yae} ‘in 琅邪', xie)
        self.assertIn(r'\textit{ziae} ‘improper or crooked', xie)
        self.assertIn(r'\textit{ziə} ‘slow or unhurried’', xie)
        she = self.entry('01-48')
        self.assertIn(r'\textit{śiaeH} ‘a house or lodging', she)
        self.assertIn(r'\textit{śiaeX} ‘stop or rest', she)
        self.assertIn(r'\textit{śiaeX} ‘release or give up’', she)

    def test_shu_separates_the_animal_illness_and_millet(self):
        animal, illness = self.entry('01-49').split('\n癙', 1)
        self.assertIn(r'\textit{śiəX} ‘a rat or mouse’', animal)
        for form in ('śiəX', 'śiəH'):
            self.assertIn(rf'\textit{{{form}}} ‘an illness', illness)
        self.assertIn(r'\textit{śiəX} ‘glutinous millet', self.entry('01-50'))

    def test_lu_series_keep_the_vessel_lookout_and_procession_distinct(self):
        vessel = self.entry('01-51')
        self.assertEqual(vessel.count(r'\textit{lu} ‘a food vessel, a spelling of 𧇄’'), 2)
        self.assertIn('the immediately preceding 𧇄', vessel)
        self.assertIn(r'\textit{luX} ‘an uncovered defensive lookout; a large shield’',
                      self.entry('01-52'))
        self.assertIn(r'\textit{luX} ‘in 鹵簿, a ceremonial procession’', self.entry('01-53'))

    def test_lu_and_lyu_preserve_the_inherited_spine_spelling(self):
        self.assertIn(r'\textit{liəX} ‘the spine; also a surname’', self.entry('01-54'))
        troop, rest = self.entry('01-55').split('\n膂', 1)
        self.assertIn(r'\textit{liəX} ‘a troop of five hundred', troop)
        self.assertIn(r'\textit{liəX} ‘the spine, also written 呂’', rest)
        self.assertIn(r'\textit{lu} ‘a black bow’', rest)

    def test_nyu_keeps_the_four_distinct_xu_cuts(self):
        section = self.entry('01-56')
        for form, gloss in (
            ('siəH', 'worn silk floss'), ('ṭhiəH', 'season or blend food'),
            ('ṇiəH', 'a surname'), ('ṇaeH', 'silk threads tangled together'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}’', section)
        tooth = self.entry('01-34')
        self.assertIn(r'{\large{\textsuperscript{aur·}}}', tooth)
        self.assertNotIn('xxx', tooth)

    def test_cu_distinguishes_roughness_horn_and_checked_variant(self):
        section = self.entry('01-58')
        for form, gloss in (
            ('tshu', 'coarse or rough'), ('dzuX', 'of an ox horn'),
            ('chiəwk', 'strike or knock against'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}', section)
        self.assertIn(r'\textit{tshu} ‘go far', self.entry('01-59'))

    def test_shu_normalizes_the_archived_comb_reading_without_duplicating_it(self):
        section = self.entry('01-62')
        self.assertIn(r'\textit{ṣiəX} ‘record or mark’', section)
        comb = section.split('\n梳', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn(r'\textit{ṣiə} ‘a comb; arrange or comb hair’', comb)
        self.assertNotIn(r'\textit{srjo}', comb)
        place = self.entry('01-63')
        self.assertIn(r'\textit{ṣiəX} ‘a place; the sound of cutting wood', place)
        self.assertIn('not an independently cut Song reading', place)

    def test_ba_assigns_the_departing_readings_to_the_written_mu_graph(self):
        rake, departing = self.entry('01-68').split('\n耙', 1)[1].split('\n杷', 1)
        self.assertIn(r'\textit{bae}', rake)
        self.assertNotIn(r'\textit{baeH}', rake)
        for form in ('baeH', 'beaH'):
            self.assertIn(rf'\textit{{{form}}} ‘an implement for working fields’', departing)

    def test_fu_keeps_the_checked_comparisons_separate_from_the_open_branch(self):
        inherited, checked = self.entry('01-67').split('(K. 771 comparisons)', 1)
        self.assertIn(r'\textit{phiuH} ‘a ritual grain vessel', inherited)
        self.assertNotIn(r'\textit{pak} ‘strike with the hand’', inherited)
        self.assertIn(r'\textit{pak} ‘strike with the hand’', checked)
        self.assertIn(r'\textit{phak} ‘strike’', checked)
        self.assertIn(r'\textit{buX} ‘a register; also in 鹵簿’', checked)
        self.assertIn(r'\textit{bak} ‘silkworm-rearing equipment’', checked)
        self.assertIn(r'\textit{biak} ‘tie or bind’', checked)

    def test_wu_separates_negation_dance_and_the_buddhist_formula(self):
        section = self.entry('01-69')
        for form, gloss in (
            ('miu', 'not have; be absent'), ('miuX', 'dance; also a surname'),
            ('hu', 'large, as glossed in the Longkan'), ('miuX', 'rich or fertile, of land'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}', section)
        variant = self.entry('01-70')
        self.assertIn(r'\textit{miu} ‘absence, in 虛无', variant)
        self.assertIn(r'\textit{mu} ‘in the Buddhist formula 南无’', variant)

    def test_shaman_and_horse_distinguish_the_attested_glosses(self):
        section = self.entry('01-72')
        self.assertIn(r'\textit{miu} ‘a ritual medium', section)
        self.assertIn(r'\textit{miu} ‘accuse falsely or slander’', section)
        self.assertNotIn(r'xx\textoverset', section)
        horse = self.entry('01-73')
        sacrifice, cursing = horse.split('\n罵', 1)
        self.assertIn(r'\textit{maeH} ‘a sacrifice at a military halt’', sacrifice)
        self.assertIn(r'\textit{maeH} ‘use hostile or abusive words’', cursing)
        self.assertIn(r'\textit{maeX} ‘curse or revile’', cursing)

    def test_ge_restores_exact_cuts_without_losing_classical_comparisons(self):
        section = self.entry('02-01')
        for form, gloss in (
            ('kak', 'a branch of a tree'), ('lak', 'in 䙔袼'),
            ('hak', 'a badger-like animal, also written 貉'),
            ('haek', 'a wooden crossbar attached to a carriage pole'),
            ('luH', 'a ceremonial carriage'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}’', section)

    def test_checked_series_distinguish_joint_weapon_tiger_and_hide(self):
        valley = self.entry('02-02')
        self.assertIn(r'\textit{khiak} ‘retreat or withdraw’', valley)
        self.assertIn(r'\textit{kiak} ‘a joint or section’', valley)
        self.assertIn(r'\textit{kiaek} ‘a branched polearm’', self.entry('02-03'))
        self.assertIn(r'\textit{kiaek} ‘grasp or hold’', self.entry('02-04'))
        self.assertIn(r'\textit{ṣaek} ‘the alarm of a tiger’', self.entry('02-05'))
        self.assertIn(r'\textit{khwak} ‘hide stripped of its hair’', self.entry('02-06'))

    def test_qu_keeps_both_eye_cuts_and_a_separate_checked_branch(self):
        opened, checked = self.entry('02-07').split('(K. 778 comparisons)', 1)
        for form in ('kiu', 'kiuH'):
            self.assertIn(rf'\textit{{{form}}} ‘look to either side’', opened)
        self.assertIn(r'\textit{giu};', opened)
        self.assertIn(r'\textit{giuH} ‘fear or be afraid’', opened)
        self.assertIn(r'\textit{kiwak} ‘look suddenly or with alarm’', checked)
        self.assertIn(r'\textit{giwak} ‘a large ape’', checked)

    def test_huo_distinguishes_catching_measuring_and_the_county(self):
        section = self.entry('02-08')
        for form, gloss in (
            ('hweak', 'measure or gauge'), ('qwaek', 'measure, in 規蒦'),
            ('qwaek', 'a county name, 濩澤'), ('hwak', 'rainwater flowing from the eaves'),
            ('hwak', 'a device used in a shallow pitfall'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}’', section)
        self.assertIn(r'\textit{xəwk} ‘a thick soup or broth’', self.entry('02-12'))

    def test_ya_and_tuo_preserve_distinct_exact_cuts(self):
        ya = self.entry('02-13')
        for form, gloss in (
            ('qaek', 'the sound of laughter'), ('qeak', 'the sound of laughter'),
            ('qaeX', 'unable to speak'), ('qaeH', "a bird's cry, in 啞啞"),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}’', ya)
        stone = self.entry('02-17')
        self.assertIn(r'\textit{thak} ‘support something with the hand', stone)
        self.assertIn(r'\textit{ciek} ‘pick up or gather, also written 摭’', stone)

    def test_tuo_separates_the_ritual_and_buddhist_readings(self):
        section = self.entry('02-22')
        for form, gloss in (
            ('ṭae', 'in the Buddhist transcription 達利咤'),
            ('ṭhae', 'disappointed, in 侘傺'),
            ('tuH', 'set down the wine cup as an offering'),
            ('ṭaeH', 'make an offering by setting down the wine cup'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}’', section)

    def test_she_distinguishes_archery_title_and_pitch(self):
        section = self.entry('02-26')
        for form, gloss in (
            ('jiek', 'shoot with bow and arrow'),
            ('źiaeH', 'shoot with a bow, including the rites and techniques of archery'),
            ('yaeH', 'in 僕射, an official title'),
            ('yiek', 'in 無射, the pitch associated with the ninth month'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}', section)
        self.assertIn(r'\textit{ṇiep} ‘watch or spy on’', self.entry('02-25'))

    def test_ruo_distinguishes_place_names_and_the_received_ni_cut(self):
        section = self.entry('02-30')
        for form, gloss in (
            ('ñiaeX', 'dry grass; also in 般若 and compound surnames'),
            ('ñiae', 'a place name in Shu'),
            ('ñie', 'in the western region name 婼羌'),
            ('ñiae', 'in the western region name 婼羌'),
            ('ṇit', 'close or intimate'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}’', section)
        self.assertIn(r'\textit{ṇik};', section)
        self.assertIn('rhyme of ode 224', section)

    def test_zuo_and_cu_keep_the_departing_witnesses_distinct(self):
        make = self.entry('02-31')
        for form, gloss in (
            ('tsak', 'do, make, rise or begin'),
            ('tsaH', 'make or construct'),
            ('tsuH', 'make or construct'),
            ('dzak', "return the host's toast"),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}’', make)
        older = self.entry('02-32')
        self.assertIn(r'\textit{tshuH} ‘vinegar or a sour condiment’', older)
        self.assertIn(r'\textit{dzak} ‘return the pledge cup, in early ritual usage’', older)

    def test_suo_and_xi_keep_the_two_rhymes_separate(self):
        rope = self.entry('02-33')
        for form, gloss in (
            ('sak', 'a rope'), ('ṣiaek', 'seek or ask for'),
            ('ṣeak', 'seek, obtain or desire'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}', rope)
        shoes = self.entry('02-35')
        self.assertIn(r'\textit{siek} ‘a shoe or slipper', shoes)
        self.assertIn(r'\textit{tshiak} ‘a surname; also an old spelling of 鵲’', shoes)
        self.assertIn(r'\textit{siaeH} ‘discharge, in 吐瀉’', shoes)

    def test_bai_and_mo_distinguish_reading_specific_glosses(self):
        white = self.entry('02-38')
        self.assertIn(r'\textit{phaek} ‘the corporeal soul, in 魂魄’', white)
        self.assertIn(r'\textit{thak} ‘destitute or without a livelihood', white)
        negative = self.entry('02-40')
        self.assertIn(r'\textit{mu} ‘in 膜拜, a form of ceremonial prostration’', negative)
        self.assertIn(r'\textit{mak} ‘a bodily membrane’', negative)

    def test_kang_and_jiang_keep_ritual_and_graphic_comparisons_distinct(self):
        neck = self.entry('03-01')
        self.assertIn(r'\textit{khaeṅ} ‘a pit, hollow or ditch’', neck)
        self.assertIn(r'\textit{khaṅH} ‘a gate’', neck)
        boundary = self.entry('03-03')
        self.assertIn(r'\textit{giaṅX} ‘strong, especially of a bow’', boundary)
        self.assertIn(r'\textit{kiaṅH} ‘the stiffness of a corpse', boundary)

    def test_jing_distinguishes_the_rice_and_strength_witnesses(self):
        ending = self.entry('03-07')
        self.assertIn(r'\textit{giaṅX} ‘the appearance of drained rice’', ending)
        self.assertIn(r'\textit{giaeṅH} ‘drain soaked rice', ending)
        capital = self.entry('03-10')
        self.assertIn(r'\textit{liaṅH} ‘search, an early textual comparison’', capital)
        self.assertIn(r'\textit{giaeṅH} ‘strong’', capital)

    def test_xing_distinguishes_all_four_cuts_and_both_hang_glosses(self):
        walking = self.entry('03-14')
        for form, gloss in (
            ('ḫaeṅ', 'walk, go or depart'), ('ḫaeṅH', 'conduct or activity'),
            ('ḫaṅ', 'a rank or row'), ('ḫaṅH', 'order or sequence'),
            ('ḫaeṅ', 'a roof beam'), ('ḫaṅ', 'a fetter or restraint'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}', walking)

    def test_ji_keeps_three_checked_cuts_and_xiang_marks_cited_spelling(self):
        grain = self.entry('03-16')
        for form, gloss in (
            ('pik', 'a grain, in 皀粒'),
            ('kip', 'the fragrance of grain'),
            ('pip', 'the fragrance of grain'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}’', grain)
        offering = self.entry('03-17')
        self.assertIn(r'\textit{hiaṅX} ‘present or receive a sacrificial offering, a spelling cited under 亨’', offering)
        self.assertIn(r'\textit{phaeṅ} ‘cook or boil, also written 烹’', offering)

    def test_guang_and_huang_distinguish_exact_heads_from_comparisons(self):
        light = self.entry('03-22')
        for form in ('kwaṅ', 'qwaṅ'):
            self.assertIn(rf'\textit{{{form}}} ‘a river name’', light)
        self.assertIn(r'\textit{kwaṅ} ‘martial’', light)
        yellow = self.entry('03-23')
        self.assertIn(r'\textit{ḫwaṅH} ‘treat book paper by dyeing’', yellow)
        self.assertIn(r'\textit{khwak} ‘extend or enlarge, in classical usage’', yellow)
        self.assertIn(r'\textit{ḫwaṅH} ‘strike or pound, also written 攩’', yellow)

    def test_wang_preserves_the_motion_comparison_and_three_water_cuts(self):
        king = self.entry('03-26')
        for form, gloss in (
            ('hiwaṅX', 'go toward, a comparison with the early graph of 往'),
            ('giwaṅ', 'plants growing wildly'),
            ('qwaṅ', 'deep and broad water'),
            ('qiwaṅX', 'the county name 汪陶'),
            ('qwaṅH', 'the smell of water'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}', king)

    def test_shang_and_chang_keep_office_and_performer_readings(self):
        office = self.entry('03-32')
        self.assertIn(r'\textit{jiaṅ} ‘the official title 尚書’', office)
        self.assertIn(r'\textit{thaṅX} ‘unrestrained, in 倜儻’', office)
        self.assertIn(r'\textit{thaṅH} ‘luck or chance’', office)
        flourishing = self.entry('03-34')
        self.assertIn(r'\textit{chiaṅ} ‘a musician or performer’', flourishing)
        self.assertIn(r'\textit{chiaṅH} ‘lead or guide’', flourishing)

    def test_yang_preserves_separate_injury_water_and_sheep_group_glosses(self):
        sunlight = self.entry('03-38')
        for form, gloss in (
            ('śiaṅ', 'injure or harm'),
            ('śiaṅH', 'die before adulthood'),
            ('thaṅ', 'rush or thrust forward'),
            ('śiaṅ', 'water flowing copiously'),
            ('thaṅH', 'hot liquid'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}', sunlight)
        sheep = self.entry('03-39')
        self.assertIn(r'\textit{dziaṅ} ‘weak’', sheep)
        self.assertIn(r'\textit{yaṅ} ‘pretend or deceive', sheep)

    def test_rang_and_liang_keep_grain_and_insect_cuts_separate(self):
        assistance = self.entry('03-42')
        self.assertIn(r'\textit{ñiaṅ} ‘the stalk of grain', assistance)
        self.assertIn(r'\textit{ñiaṅX} ‘abundant, in 豐穰’', assistance)
        good = self.entry('03-43')
        self.assertIn(r'\textit{laṅ} ‘a mantis, in 螳蜋’', good)
        self.assertIn(r'\textit{liaṅ} ‘a dung beetle, in 蜣蜋’', good)

    def test_cang_and_qiang_distinguish_exact_readings_and_wall_placement(self):
        granary = self.entry('03-48')
        for reading, gloss in (('tshiaṅ', 'a spear or lance'),
                               ('tṣhaeṅ', 'an ominous star, in 欃槍')):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', granary)
        bed = self.entry('03-49')
        for reading, gloss in (('dziaṅ', 'kill or injure'),
                               ('tsaṅ', 'in the name 戕牁, also written 牂牁'),
                               ('ka', 'a spelling of 牁, according to Lu Yun')):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', bed)
        wall = r'\textit{dziaṅ} ‘a wall, also written 牆’'
        self.assertIn(wall, bed)
        self.assertIn(wall, self.entry('03-50'))

    def test_sang_restores_split_table_without_duplicating_bed_reading(self):
        self.assertNotIn(r'\gsctarget{03-51}', self.book)
        self.assertIn(r'\textit{dẓiaṅ} ‘a bed or sleeping platform’', self.entry('03-49'))
        tree = self.entry('03-53')
        self.assertIn(r'\large{saṅ₃}', tree)
        self.assertIn(r'\textit{saṅ} ‘a mulberry tree; also a surname’', tree)
        self.assertIn(r'\textit{saṅX} ‘the forehead’', tree)
        self.assertIn(r'\large{saṅ₄}', self.entry('03-56'))
        mourning = self.entry('03-54')
        self.assertIn(r'\textit{saṅ} ‘death or mourning, also written 𠸶’', mourning)
        self.assertIn(r'\textit{saṅH} ‘lose or perish, also written 𠸶’', mourning)

    def test_fang_distinguishes_neighbour_glosses_and_peng_cited_spelling(self):
        direction = self.entry('03-57')
        for gloss in ('learn or imitate, referred back to 倣', 'bright'):
            self.assertIn(rf'\textit{{piaṅX}} ‘{gloss}’', direction)
        self.assertIn(r'\textit{paṅH} ‘a boatman experienced in handling water’', direction)
        self.assertIn(r'\textit{piaṅH} ‘two boats joined side by side’', direction)
        cooking = self.entry('03-60')
        self.assertIn(r'\textit{phaeṅ} ‘cook or boil, a spelling cited under 亨’', cooking)
        self.assertIn(r'\gsclink{03-17}', cooking)

    def test_mang_preserves_three_grass_cuts_and_received_fear_gloss(self):
        grass = self.entry('03-64')
        for reading, gloss in (('maṅX', 'dense or wild grass; also a surname'),
                               ('muX', 'old or withered grass'),
                               ('muwX', 'dense or wild grass, in 草莽')):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', grass)
        loss = self.entry('03-65')
        self.assertIn(r'\textit{maṅ} ‘frightened, referred back to 恾’', loss)
        for reading in ('maṅ', 'miaṅH'):
            self.assertIn(rf'\textit{{{reading}}} ‘a valley name in Jingzhao’', loss)

    def test_wang_and_meng_keep_lunar_and_covenant_heads_separate(self):
        moon = self.entry('03-66')
        for reading, gloss in (
            ('miaṅH', 'the full moon, paired with the quarter moon in 弦朢'),
            ('miaṅ', 'the lunar phase, in 弦朢'),
            ('miaṅH', 'blame or criticize, in the Shuowen'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', moon)
        bright = self.entry('03-68')
        self.assertIn(r'\textit{miaeṅ} ‘make a sworn covenant’', bright)
        self.assertIn(r'\textit{maeṅH} ‘the place name 盟津’', bright)

    def test_hai_keeps_laughter_cough_and_secondary_heads_distinct(self):
        branch = self.entry('04-02')
        for reading, gloss in (
            ('həy', 'smile, of a young child'),
            ('khəyH', 'cough, a textual reading distinguished from smiling'),
            ('qaeyH', 'pass an eructation, as for preceding 䬵'),
            ('heayX', 'in the personal name 無侅'),
            ('kheayH', 'work with diligence and effort'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', branch)
        warning = self.entry('04-03')
        self.assertIn(r'\textit{heayX} ‘beat or strike, in 駴擊’', warning)
        self.assertIn(r'\textit{kək} ‘in the Buddhist garment term 衣裓’', warning)

    def test_gui_keeps_vessel_comparison_apart_from_received_cuts(self):
        basket = self.entry('04-04')
        self.assertIn(r'\textit{gi} ‘bean stalks’', basket)
        self.assertIn(r'\textit{ki} ‘a vegetable resembling bracken’', basket)
        vessel = self.entry('04-08')
        for reading, gloss in (
            ('kwiyX', 'a ritual vessel, on the early comparison with 簋'),
            ('khyiw', 'in the expression 𣪘屈'),
            ('kiuwH', 'strike forcefully'),
            ('kiuwH', 'be satiated'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', vessel)

    def test_jiu_distinguishes_road_and_fungus_and_keeps_both_cheekbone_cuts(self):
        nine = self.entry('04-12')
        for reading, gloss in (
            ('gwiy', 'the cheekbone or facial bones'),
            ('giuw', 'the bone of the cheek'),
            ('gwiy', 'a thoroughfare, also written 逵; also in 鍾馗'),
            ('giuw', 'an edible fungus, in 中馗'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', nine)
        face = self.entry('04-09')
        self.assertIn(r'\textit{kwiyX} ‘a small head, with a reference to the level cut’', face)
        self.assertIn(r'\textit{khwiyX} ‘an honest or attractive mien, in textual comparisons’', face)

    def test_qiu_keeps_earthwork_deer_and_spoon_cuts_distinct(self):
        seek = self.entry('04-15')
        for reading, gloss in (
            ('kiu', 'fill with earth, in preparing a wall'),
            ('giuw', 'long, as in the description of a roe deer'),
            ('gyiw', 'curved, of a ritual spoon'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', seek)
        mortar = self.entry('04-16')
        self.assertIn(r'\textit{giuwH} ‘a coffin, an old spelling of preceding 柩’', mortar)

    def test_you_and_xi_keep_the_two_park_and_beauty_heads(self):
        hand = self.entry('04-17')
        self.assertIn(r'\textit{ḫiuwH} ‘an enclosed garden or park’', hand)
        self.assertIn(r'\textit{ḫiuwk} ‘a park or preserve, with a reference to the departing cut’', hand)
        joy = self.entry('04-21')
        self.assertIn(r'\textit{xi} ‘be beautiful; also play or roam’', joy)
        self.assertIn(r'\textit{xiH} ‘pleasing or of beautiful appearance’', joy)
        self.assertIn(r'\textit{chiH} ‘a great sacrifice or sacrificial millet’', joy)

    def test_doubt_distinguishes_received_cuts_and_tai_restores_the_printed_graph(self):
        doubt = self.entry('04-23')
        for reading, gloss in (
            ('ṅik', 'stop or hold still, a textual reading'),
            ('ṅiX', 'usurp a position or rank'),
            ('ṅiH', 'hesitate to go forward, in 佁儗'),
            ('ṅəyH', 'simple or foolish, in 儓儗'),
            ('həyH', 'foolish, in 儓儗, with a reference to 礙'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', doubt)
        tai = self.entry('04-25')
        self.assertIn(r'\textit{dəy} ‘a raised platform or terrace; also a surname’', tai)
        tai_woman = tai.split('\n嬯\n', 1)[1]
        self.assertIn(r'\textit{dəy} ‘dull or slow-witted’', tai_woman)

    def test_zhi_and_chi_keep_the_exact_cuts_and_canonical_cross_reference(self):
        stop = self.entry('04-26')
        for reading, gloss in (
            ('ciX', 'a site for sacrifice to the Five Emperors'),
            ('jiX', 'a sacrificial site, referred to the 諸市 cut'),
            ('ḍiX', 'store or lay up'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', stop)
        self.assertIn(r'齒~\gsclink{04-29}', stop)
        self.assertIn(r'see 止~\gsclink{04-26}', self.entry('04-29'))
        self.assertIn(r'柹 and 柿 at \gsclink{26-28}', self.entry('04-28'))

    def test_yi_separates_the_added_exact_heads_from_textual_readings(self):
        use = self.entry('04-30')
        for reading, gloss in (
            ('yi', 'in the place name 盱眙'),
            ('ṭhiH', 'stare straight ahead'),
            ('ḍiṅH', 'stare, a textual comparison'),
            ('yiəyX', 'stupid or foolish, referred to by the 羊己 head'),
            ('dəyX', 'reach or come to, as for preceding 迨'),
            ('ḍiyH', 'govern or put in order'),
            ('ḍiH', 'govern or put in order, with a reference to the level cut'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', use)

    def test_yi_chin_preserves_both_consort_and_aromatic_plant_cuts(self):
        chin = self.entry('04-34')
        for reading, gloss in (
            ('ki', 'the Zhou ruling surname'),
            ('yi', "a title for a king's consort, with a reference to the other cut"),
            ('ciX', 'an aromatic plant'),
            ('chiəyX', 'an aromatic plant, at the other received cut'),
            ('chiX', 'an aromatic plant, in the inherited reading comparison'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', chin)
        ended = self.entry('04-31').split('\n异', 1)[1]
        self.assertIn(r'\textit{yi} ‘cease or finish, glossed by 已’', ended)
        self.assertIn(r'\textit{yiH} ‘an exclamation, in 异哉; also withdraw or raise’', ended)

    def test_li_restores_the_printed_checked_graph_and_separate_cracking_head(self):
        village = self.entry('04-35')
        plant = village.split('\n荲\n', 1)[1].split(r'\begin{itemize}', 1)[0]
        for reading in ('ṭhik', 'hiuwk', 'ṭhiuwk'):
            self.assertIn(rf'\textit{{{reading}}}', plant)
        burial = village.split('\n薶', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn(r'\textit{meay} ‘bury or conceal, as for preceding 埋’', burial)
        self.assertNotIn(r'\textit{meaj}', burial)
        pull = self.entry('04-36')
        split = pull.split('\n𠩺\n', 1)[1].split('\n漦\n', 1)[0]
        self.assertIn(r'\textit{xi} ‘crack or split’', split)
        self.assertIn(r'\textit{li} ‘draw or pull’', pull)
        self.assertIn(r'\textit{ẓi} ‘saliva or froth; also flow downstream’', pull)

    def test_nai_and_er_keep_separate_received_and_inherited_readings(self):
        nai = self.entry('04-38')
        for reading, gloss in (
            ('nəyX', 'a large tripod cauldron'),
            ('nəyH', 'a large tripod cauldron'),
            ('ñiṅH', 'uncut grass'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', nai)
        ear = self.entry('04-40')
        mouth = ear.split('\n咡', 1)[1].split('\n餌', 1)[0]
        self.assertIn(r'\textit{ñi} ‘the lips or corner of the mouth’', mouth)
        self.assertIn(r'\textit{ñiH} ‘the lips or corner of the mouth, referred to by the level cut’', mouth)
        self.assertIn(r'\textit{ñiX};', mouth)
        self.assertIn(r'\textit{nəyH} ‘a surname’', ear)

    def test_er_distinguishes_the_place_name_from_the_rising_multitude(self):
        er = self.entry('04-41')
        for reading, gloss in (
            ('ñi', 'fish roe'),
            ('ñiuwk', 'fish roe; also a fish name'),
            ('ñi', 'a place name, as for preceding 𨼏'),
            ('nuwX', 'a multitude, in 眾陾'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', er)
        self.assertIn(r'烖 (\gsclink{04-45})', self.entry('04-42'))

    def test_cai_distinguishes_year_and_transport_and_both_planting_and_board_cuts(self):
        cai = self.entry('04-45')
        for reading, gloss in (
            ('tsəyX', 'a year, with a reference to the departing reading'),
            ('tsəyH', 'a year; also an event, a rule or riding'),
            ('dzəyH', 'transport or carry'),
            ('tsəy', 'plant or sow'),
            ('dzəyH', 'a long board for building a wall'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', cai)
        self.assertIn(r'\textit{tṣi} ‘black silk, as for preceding 緇’', cai)

    def test_cai_restriction_table_is_distinct_from_blue_silk(self):
        cai = self.entry('04-46')
        self.assertIn(r'\textit{dzəy} ‘only or barely, with a reference to the departing cut’', cai)
        self.assertIn(r'\textit{dzəyH} ‘only or barely’', cai)
        self.assertIn(r'\gsclink{36-23}', cai)
        self.assertNotIn(r'\textit{ṣaem}', cai)

    def test_zi_series_distinguish_black_demonstrative_and_tree_readings(self):
        self.assertIn(r'\textit{ḫwen} ‘black, as explained in the Shuowen’', self.entry('04-49'))
        self.assertIn(r'\textit{tsi} ‘this; the received head is written 兹’', self.entry('04-49'))
        zi = self.entry('04-50')
        for reading, gloss in (
            ('tṣi', 'a standing dead tree'),
            ('tṣiH', 'a standing dead tree, also written 檣'),
            ('tṣhi', 'a screened carriage, with a reference to the other cut'),
            ('tṣi', 'black silk'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', zi)
        self.assertNotIn(r'\textit{tsri}', zi)

    def test_shi_and_si_group_preserves_reading_specific_references(self):
        shi = self.entry('04-52')
        for reading, gloss in (
            ('ṣiX', 'swift, with a reference to the departing cut'),
            ('ṣiH', 'swift'),
            ('dẓiH', 'serve or employ; also establish'),
            ('tṣiH', 'thrust or insert a blade, also written 剚'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', shi)
        self.assertIn(r'\textit{ziH} ‘feed, as for preceding 飤’', self.entry('04-53'))
        si = self.entry('04-54')
        self.assertIn(r'\textit{ṣeay} ‘make a slip in speaking’', si)
        self.assertIn(r'\textit{tshəy} ‘have many abilities or talents’', si)

    def test_bi_group_distinguishes_printed_piy_and_bridge_comparisons(self):
        self.assertIn(r'\textit{du} ‘plan or devise, a popular spelling of preceding 圖’', self.entry('04-57'))
        pi = self.entry('04-58')
        self.assertIn(r'\huge{圮}', pi)
        self.assertIn(r'\textit{biyX} ‘collapse, overturn or destroy’', pi)
        self.assertIn(r'\textit{biyH} ‘be angry or pressed, as for preceding 𡚤’', self.entry('04-59'))

    def test_reins_has_its_own_printed_series(self):
        reins = self.entry('04-60')
        self.assertIn(r'\huge{轡}', reins)
        self.assertIn(r"\textit{piyH} ‘a horse's reins’", reins)
        self.assertIn(r'\gsclink{05-36}', reins)

    def test_bu_keeps_checked_negation_and_the_distinct_scooping_and_millet_cuts(self):
        bu = self.entry('04-61')
        self.assertIn(r'\textit{piut} ‘not, as 弗’', bu)
        pou = bu.split('\n掊', 1)[1].split('\n踣', 1)[0]
        for reading in ('puwX', 'baew', 'biuw', 'buw'):
            self.assertIn(rf'\textit{{{reading}}} ‘', pou)
        millet = bu.split('\n秠', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', millet), ['phiy', 'phiuw', 'phiyX', 'phiuwX'])
        self.assertIn(r'\textit{bu} ‘in the Buddhist transcription 菩提’', bu)
        self.assertIn(r'\textit{bək} ‘a plant, with a reference to the bu reading’', bu)

    def test_shared_fangjiu_cut_keeps_distinct_burden_and_wife_glosses(self):
        fu = self.entry('04-62')
        for gloss in (
            'carry or bear a load; also fail to repay a debt or requite a kindness',
            'the plant named 王萯',
        ):
            self.assertIn(rf'\textit{{biuwX}} ‘{gloss}’', fu)
        self.assertIn(r'\textit{biuwX} ‘a wife;', self.entry('04-63'))
        self.assertIn(r'\textit{muwX} ‘a unit of field area;', self.entry('04-66'))

    def test_mother_branches_preserve_the_hand_authored_prohibition(self):
        entry = self.entry('04-64')
        self.assertIn(r'\huge{毋}', entry)
        self.assertIn(r'\textit{miu} ‘a prohibitive particle;', entry)
        self.assertIn(r'\item {\Large{母}}', entry)
        self.assertIn(r'\item {\Large{每}}', entry)
        self.assertIn(r'\textit{muwH} ‘a woman who teaches;', entry)
        for reading, gloss in (('hwəyX', 'regret'), ('hwəyH', "change one's mind")):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}', entry)

    def test_he_retains_distinct_glosses_for_its_two_checked_cuts(self):
        entry = self.entry('05-03')
        self.assertIn(r'\textit{ḫeak} ‘be real or verify what is real’', entry)
        self.assertIn(r'\textit{ḫet} ‘in the expression 邀覈’', entry)

    def test_xu_distinguishes_the_quiet_cuts_and_keeps_the_comparative_egg_reading(self):
        entry = self.entry('05-07')
        for form in ('hwiyH', 'hwik'):
            self.assertIn(rf'\textit{{{form}}} ‘quiet', entry)
        self.assertIn(r'\textit{hiwiek};', entry)
        self.assertIn(r"\textit{hwek} ‘a bird's egg that breaks’", entry)
        self.assertNotIn(r'\textit{xwek}', entry)

    def test_yi_and_zhi_keep_both_drink_and_clay_cuts(self):
        drink = self.entry('05-10').split('\n醷', 1)[1].split('\n億', 1)[0]
        for reading in ('qik', 'qiX'):
            self.assertIn(rf'\textit{{{reading}}} ‘plum juice, a drink’', drink)
        clay = self.entry('05-12').split('\n埴', 1)[1].split('\n殖', 1)[0]
        for reading in ('jik', 'chiH'):
            self.assertIn(rf'\textit{{{reading}}} ‘sticky clay’', clay)

    def test_zhi_distinguishes_weaving_and_knowledge_from_the_departing_words(self):
        entry = self.entry('05-13')
        for form, gloss in (
            ('cik', 'weave'), ('ciH', 'figured fabric'),
            ('śik', 'know or recognize'), ('ciH', 'a distinguishing mark'),
        ):
            self.assertIn(rf'\textit{{{form}}} ‘{gloss}', entry)

    def test_yi_arrow_keeps_the_bag_spelling_and_its_host(self):
        bag = self.entry('05-16').split('\n袋', 1)[1].split(r'\begin{itemize}', 1)[0]
        self.assertIn(r'\textit{dəyH} ‘a bag, as for preceding 帒’', bag)
        self.assertNotIn(r'\textit{dojH}', bag)

    def test_yi_water_and_shi_name_keep_distinct_readings(self):
        water = self.entry('05-17').split('\n瀷', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn(r'\textit{yik} ‘a gathering of water’', water)
        self.assertIn(r'\textit{chik} ‘accumulated standing water’', water)
        food = self.entry('05-19').split('\n蝕', 1)[0]
        self.assertIn(r'\textit{jik} ‘eat or drink', food)
        self.assertIn(r'\textit{yiH} ‘in the personal name 酈食其’', food)

    def test_li_restores_both_readings_of_the_county_and_wood_graph(self):
        wood = self.entry('05-21').split('\n朸', 1)[1].split(r'\begin{itemize}', 1)[0]
        self.assertIn(r'\textit{lik} ‘the name of a county in Pingyuan’', wood)
        self.assertIn(r'\textit{lək} ‘the grain of wood; also a county name’', wood)

    def test_mai_keeps_wheat_separate_from_lai_and_its_spelling_references(self):
        wheat, arrival = self.entry('05-22').split(r'\item {\Large{來}}', 1)
        self.assertIn(r'\textit{meak} ‘wheat', wheat)
        self.assertIn(r'\textit{ləy} ‘come, arrive or return', arrival)
        self.assertIn(r'\textit{ləy} ‘a wild cat, as for preceding 𧳟’', arrival)
        self.assertIn(r'\textit{ləyH} ‘labour, as for preceding 徠’', arrival)

    def test_ze_distinguishes_head_inclination_from_the_sun(self):
        head, sun = self.entry('05-27').split('\n𣅔', 1)
        self.assertIn(r'\textit{tṣik} ‘incline the head’', head)
        self.assertIn(r'\textit{let} ‘incline leftward’', head)
        self.assertIn(r'\textit{tṣik} ‘the sun inclining', sun)
        self.assertIn('籀文 gloss of 𠨮 follows 夨, not the sun', sun)

    def test_bei_distinguishes_turning_away_from_the_back(self):
        north = self.entry('05-32')
        self.assertIn(r'\textit{bwəyH} ‘the northern domain of the Shang capital, as for preceding 鄁’', north)
        back = north.split(r'\item {\Large{背}}', 1)[1].split('\n偝', 1)[0]
        self.assertIn(r'\textit{bwəyH} ‘turn away or abandon', back)
        self.assertIn(r'\textit{pwəyH} ‘the back of the body’', back)

    def test_fu_keeps_splitting_and_assistant_cuts_distinct(self):
        deputy = self.entry('05-33').split('\n副', 1)[1].split('\n𠠦', 1)[0]
        self.assertIn(r'\textit{phik} ‘split or cleave’', deputy)
        self.assertIn(r'\textit{phiuwk} ‘split, with a reference to the departing cut’', deputy)
        self.assertIn(r'\textit{phiuwH} ‘a second or assistant', deputy)

    def test_fu_distinguishes_service_carriage_and_quiver(self):
        service, quiver = self.entry('05-35').split('\n箙', 1)
        self.assertIn(r'\textit{biuwk} ‘serve; clothing', service)
        self.assertIn(r'\textit{biuwX} ‘a carriage box', service)
        self.assertIn(r'\textit{biuwk} ‘a container for a bow or crossbow’', quiver)
        self.assertIn('子結 with 治 and an explicit 房六 reference', quiver)

    def test_mao_distinguishes_insignia_from_both_turtle_readings(self):
        jade = self.entry('05-37').split('\n瑁', 1)[1].split('\n帽', 1)[0]
        self.assertIn(r'\textit{mawH} ‘a jade tablet held by the sovereign’', jade)
        for form in ('mwəyH', 'məwk'):
            self.assertIn(rf'\textit{{{form}}} ‘the hawksbill turtle', jade)

    def test_geng_keeps_rope_and_stretching_variants_distinct(self):
        rope = self.entry('06-01').split('\n緪', 1)[1]
        self.assertIn(r'\textit{kəṅ} ‘a thick rope’', rope)
        self.assertIn(r'\textit{kəṅH} ‘stretch taut; also written 絚’', rope)
        self.assertIn('level rhyme-book head writes the alternate as 絙', rope)

    def test_gong_keeps_the_exact_carriage_reading_beside_comparisons(self):
        handhold = self.entry('06-05').split('\n鞃', 1)[1]
        self.assertIn(r'\textit{ḫwəṅ} ‘a handhold in the middle of a carriage crossbar’', handhold)
        self.assertIn('exact 古弘 writes 𩉦, not 鞃', handhold)

    def test_xing_keeps_the_restored_departing_form_as_a_comparison(self):
        nose = self.entry('06-07')
        self.assertIn(r'\textit{xiṅH} ‘blow or clear the nose’', nose)
        self.assertIn('the long-standing rising reading in later lexicography', nose)

    def test_ying_preserves_both_fitting_and_response_readings(self):
        response = self.entry('06-08').split('\n應', 1)[1].split('\n膺', 1)[0]
        self.assertIn(r'\textit{qiṅ} ‘ought or be fitting', response)
        self.assertIn(r'\textit{qiṅH} ‘respond or correspond’', response)

    def test_cheng_keeps_the_rising_personal_name_separate_from_lifting(self):
        cheng = self.entry('06-10').split('\n㞼', 1)[0]
        self.assertIn(r'\textit{jiṅ} ‘lift or hold', cheng)
        self.assertIn(r'\textit{ciṅX} ‘the name of a prince of Qiao in the Jin’', cheng)

    def test_sheng_distinguishes_bearing_from_prevailing(self):
        victory = self.entry('06-13').split('\n勝', 1)[1].split('\n滕', 1)[0]
        self.assertIn(r'\textit{śiṅ} ‘be capable of bearing or lifting’', victory)
        self.assertIn(r'\textit{śiṅH} ‘win, overcome or surpass', victory)

    def test_neng_distinguishes_turtle_ability_and_unexplained_word(self):
        capacity = self.entry('06-18').split('\n態', 1)[0]
        self.assertIn(r'\textit{nəy} ‘a three-legged softshell turtle', capacity)
        self.assertIn(r'\textit{nəṅ} ‘able or skilful', capacity)
        self.assertIn(r'\textit{nəṅX} ‘a word attributed to a non-Chinese language', capacity)
        self.assertIn(r'\textit{nəyH} ‘skill or ability', capacity)

    def test_beng_distinguishes_the_grave_target_and_movement_readings(self):
        target = self.entry('06-20').split('\n堋', 1)[1].split('\n掤', 1)[0]
        self.assertIn(r'\textit{pəṅH} ‘lower a coffin or close the grave', target)
        self.assertIn(r'\textit{bəṅ} ‘a target or butt for archery’', target)
        self.assertIn(r'\textit{phəṅ} ‘shake or vibrate’', target)

    def test_sheng_fish_keeps_spawn_and_frog_separate(self):
        fish = self.entry('06-24').split('\n鱦', 1)[1].split(r'\begin{itemize}', 1)[0]
        self.assertIn(r'\textit{jiṅH} ‘fish roe or spawn’', fish)
        self.assertIn(r'\textit{yiṅH} ‘a small fish’', fish)
        self.assertIn(r'\textit{maeṅX} ‘a kind of frog’', fish)

    def test_xi_distinguishes_received_xi_readings_from_the_classical_comparison(self):
        speech = self.entry('07-01').split('\n謑', 1)[1].split('\n豀', 1)[0]
        self.assertIn(r'\textit{heyX} ‘disgrace or shame’', speech)
        self.assertIn(r'\textit{hey} ‘perverse, in Karlgren', speech)
        self.assertIn(r'\textit{heayH} ‘angry speech’', speech)
        self.assertIn(r'\textit{haeH} ‘angry speech’', speech)

    def test_zhi_distinguishes_the_two_gui_glosses(self):
        shelf = self.entry('07-03').split('\n庋', 1)[1].split('\n屐', 1)[0]
        self.assertIn(r'\textit{kieX} ‘a food shelf or cupboard’', shelf)
        self.assertIn(r'\textit{kiweX} ‘a sacrifice to mountains', shelf)

    def test_shi_separates_clan_and_names(self):
        clan = self.entry('07-06').split('\n坁', 1)[0]
        self.assertIn(r'\textit{jieX} ‘a clan or lineage’', clan)
        self.assertIn(r'\textit{cie} ‘a syllable in names', clan)
        self.assertIn(r'\textit{tsieṅ} ‘in the county name', clan)

    def test_jie_distinguishes_all_four_received_cuts(self):
        release = self.entry('07-07').split('\n懈', 1)[0]
        self.assertIn(r'\textit{ḫeaX} ‘understand', release)
        self.assertIn(r'\textit{keaX} ‘unloose', release)
        self.assertIn(r'\textit{keaH} ‘remove or release', release)
        self.assertIn(r'\textit{ḫeaH} ‘bend or wind', release)

    def test_xi_distinguishes_the_bell_and_cauldron(self):
        metal = self.entry('07-09').split('\n鑴', 1)[1]
        self.assertIn(r'\textit{hwey} ‘a large cooking cauldron’', metal)
        self.assertIn(r'\textit{hiwie} ‘a large bell’', metal)

    def test_ni_keeps_level_checked_and_departing_rainbow_readings(self):
        rainbow = self.entry('07-11').split('\n霓', 1)[1].split('\n蜺', 1)[0]
        self.assertIn(r'\textit{ṅey} ‘a secondary rainbow’', rainbow)
        self.assertIn(r'\textit{ṅet} ‘a rainbow’', rainbow)
        self.assertIn(r'\textit{ṅeyH} ‘a rainbow’', rainbow)

    def test_di_distinguishes_the_three_appropriate_readings(self):
        suitable = self.entry('07-12').split(r'{\Large{適}}', 1)[1].split('\n擿', 1)[0]
        self.assertIn(r'\textit{śiek} ‘enjoy, be agreeable', suitable)
        self.assertIn(r'\textit{ciek} ‘go to’', suitable)
        self.assertIn(r'\textit{tek} ‘follow’', suitable)

    def test_shi_separates_the_dike_boundary_and_obstruction_readings(self):
        bank = self.entry('07-14').split('\n堤', 1)[1].split('\n媞', 1)[0]
        self.assertIn(r'\textit{tey} ‘a dike, as for preceding 隄’', bank)
        self.assertIn(r'\textit{jie} ‘delimit territory', bank)
        self.assertIn(r'\textit{teyX} ‘be impeded or held back’', bank)

    def test_zhi_distinguishes_the_stalking_and_fabulous_animal_glosses(self):
        animal = self.entry('07-16')
        self.assertIn(r'\textit{ḍieX} ‘a creature without legs', animal)
        self.assertIn(r'\textit{ḍeaX} ‘the fabulous animal 解廌', animal)

    def test_hua_keeps_the_printed_licking_comparison_separate(self):
        lick = self.entry('07-18')
        self.assertIn(r'\textit{źieX} ‘lick, in the classical comparison’', lick)
        self.assertIn(r'神帋 gloss is under 舓 with 舐 (\gsclink{07-06})', lick)
        self.assertIn('咶 heads concern breathing', lick)

    def test_yi_distinguishes_service_stove_and_epidemic_at_one_exact_cut(self):
        service, stove = self.entry('08-08').split('\n垼', 1)
        stove, epidemic = stove.split('\n疫', 1)
        self.assertIn(r'\textit{yiwek} ‘serve on frontier garrison duty’', service)
        self.assertIn(r'\textit{yiwek} ‘an earthen stove', stove)
        self.assertIn(r'\textit{yiwek} ‘an epidemic affecting the people’', epidemic)

    def test_yi_distinguishes_ease_and_change_and_leaves_cloth_comparisons_unglossed(self):
        ease, cloth = self.entry('08-12').split('\n緆', 1)
        cloth, garment = cloth.split('\n裼', 1)
        garment = garment.split('\n錫', 1)[0]
        self.assertIn(r'\textit{yieH} ‘easy or simple; also clear away vegetation’', ease)
        self.assertIn(r'\textit{yiek} ‘change, alter or exchange;', ease)
        self.assertIn(r'\textit{sek} ‘fine cloth’', cloth)
        self.assertIn(r'\textit{sek} ‘bare the upper body or shoulder’', garment)
        self.assertIn(r'\textit{theyH};', cloth)
        self.assertIn(r'\textit{theyH};', garment)

    def test_tablet_series_keeps_three_received_fence_cuts_and_three_stalk_cuts(self):
        tablets, fence = self.entry('08-15').split('\n栅', 1)
        stalks = self.entry('08-16')
        self.assertIn('a bound set of tablets', tablets)
        self.assertIn(r'\textit{tṣheak} ‘an enclosure of upright timbers', fence)
        self.assertIn(r'\textit{tṣhaek} ‘a village stockade', fence)
        self.assertIn(r'\textit{ṣaenH} ‘a fence', fence)
        self.assertIn(r'\textit{tṣheak} ‘a divination stalk or tally’', stalks)
        self.assertIn(r'\textit{kep} ‘chopsticks’', stalks)
        self.assertIn(r'\textit{keap} ‘chopsticks; also implements', stalks)

    def test_axe_series_keeps_complexion_gloss_on_the_exact_spelling(self):
        _, comparison = self.entry('08-18').split('\n晳', 1)
        comparison, complexion = comparison.split('\n皙', 1)
        complexion, rinsing = complexion.split('\n淅', 1)
        self.assertIn(r'\textit{sek};', comparison)
        self.assertIn(r'\textit{sek} ‘fair in complexion’', complexion)
        self.assertIn(r'\textit{sek} ‘wash or rinse rice’', rinsing)

    def test_bi_distinguishes_the_lameness_and_deviance_cuts(self):
        _, body = self.entry('08-19').split('\n躄', 1)
        lame, deviant = body.split('\n僻', 1)
        deviant = deviant.split('\n擗', 1)[0]
        self.assertIn(r'\textit{pyiek} ‘lame or unable to walk’', lame)
        self.assertIn(r'\textit{byiek} ‘fall down’', lame)
        self.assertIn(r'\textit{phyiek} ‘mistaken or deviant’', deviant)
        self.assertIn(r'\textit{phek} ‘deviant or eccentric’', deviant)

    def test_mi_restores_an_independent_seeking_head(self):
        seeking = self.entry('08-20')
        self.assertIn(r'\huge{覓}', seeking)
        self.assertIn(r'\textit{mek} ‘seek or look for’', seeking)
        self.assertNotIn(r'\textit{meak}', seeking)

    def test_chapter_eight_distinguishes_the_lid_from_the_cover_comparison(self):
        self.assertIn(r'\textit{mek} ‘a lid for a cauldron’', self.entry('08-21'))
        cover = self.entry('08-22')
        self.assertIn(r'\textit{mek} ‘a cover, in the printed comparison’', cover)
        self.assertIn('does not supply an exact Guangyun head', cover)

    def test_chapter_eight_restores_the_exact_silk_thread_graph(self):
        thread = self.entry('08-23')
        self.assertIn(r'\huge{糸}', thread)
        self.assertIn(r'\textit{mek} ‘fine silk thread;', thread)
        self.assertNotIn(r'\huge{絲}', thread)

    def test_chapter_eight_keeps_veins_rain_and_both_looking_cuts_distinct(self):
        vessels, rain = self.entry('08-24').split('\n霢', 1)
        rain, looking = rain.split('\n覛', 1)
        self.assertIn('the vessels or channels of blood', vessels)
        self.assertIn(r'\textit{meak} ‘light rain, in 霢霂’', rain)
        self.assertIn(r'\textit{meak} ‘look at or inspect;', looking)
        self.assertIn(r'\textit{mek} ‘seek, as for preceding 覓;', looking)
        self.assertIn(r'\gsclink{11-24}', looking)

    def test_chapter_nine_distinguishes_shin_stem_and_chime_cuts(self):
        stem = self.entry('09-01')
        self.assertIn(r'\textit{ḫeṅX} ‘the shin’', stem)
        self.assertIn(r'\textit{ḫeaṅ} ‘the stem of a plant’', stem)
        self.assertIn(r'\textit{qeaṅ} ‘in 姚莖, a plant name', stem)
        chime = self.entry('09-02').split('\n磬', 1)[0]
        self.assertIn(r'\textit{kheṅH} ‘a stone chime, the large-seal spelling', chime)
        self.assertIn(r'\textit{kheaṅ} ‘an opponent or match’', chime)

    def test_chapter_nine_separates_the_bow_implement_and_mat_cuts(self):
        frame = self.entry('09-03').split('\n檠', 1)[1]
        self.assertIn(r'\textit{giaeṅ} ‘a device for straightening a bow’', frame)
        self.assertIn(r'\textit{kiaeṅX} ‘a device for straightening a bow’', frame)
        self.assertIn(r'\textit{giaeṅH} ‘in 檠子, the name of a kind of mat’', frame)

    def test_chapter_nine_separates_open_country_and_empty_from_cloth(self):
        country, cloth = self.entry('09-08').split('\n絅', 1)
        cloth = cloth.split('\n泂', 1)[0]
        self.assertIn(r'\textit{ḫweṅX} ‘empty’', country)
        self.assertIn(r'\textit{khweṅX} ‘a garment’', cloth)
        self.assertIn(r'\textit{kweṅ} ‘pull taut’', cloth)

    def test_chapter_nine_restores_striking_and_intoxication_under_ding(self):
        _, striking = self.entry('09-11').split('\n打', 1)
        striking, intoxication = striking.split('\n酊', 1)
        self.assertIn(r'\textit{teṅX} ‘strike or hit’', striking)
        self.assertIn(r'\textit{taeṅX} ‘strike or hit’', striking)
        self.assertIn(r'\textit{teṅX} ‘drunk, in 酩酊’', intoxication)

    def test_chapter_nine_separates_ritual_offering_from_stored_food(self):
        offering = self.entry('09-13')
        self.assertIn(r'\textit{denH} ‘set out a ritual offering;', offering)
        self.assertIn(r'\textit{teṅH} ‘store or set out food, following preceding 飣’', offering)

    def test_chapter_nine_separates_holding_grain_and_abundance(self):
        vessel = self.entry('09-14').split('\n盛', 1)[1]
        self.assertIn(r'\textit{jieṅ} ‘put or hold grain in a vessel’', vessel)
        self.assertIn(r'\textit{jieṅH} ‘abundant or flourishing;', vessel)

    def test_chapter_nine_keeps_rain_and_the_ethnonym_in_separate_cuts(self):
        rain = self.entry('09-19').split('\n零', 1)[1].split('\n鴒', 1)[0]
        self.assertIn(r'\textit{leṅ} ‘fall; also light rain or a surname’', rain)
        self.assertIn(r'\textit{leṅH} ‘fall, in 零落’', rain)
        self.assertIn(r'\textit{len} ‘in the name of the Xianling Qiang’', rain)

    def test_chapter_nine_separates_the_well_spelling_and_surname(self):
        surname, pit = self.entry('09-22').split(r'\item {\Large{丼}}', 1)[1].split('\n穽', 1)
        self.assertIn(r'\textit{tsieṅX}', surname)
        self.assertIn(r'\textit{tomX} ‘a surname’', surname)
        self.assertIn(r'\textit{dzieṅH} ‘a pitfall or trap’', pit)

    def test_chapter_nine_distinguishes_three_exact_request_cuts(self):
        request = self.entry('09-25').split('\n請', 1)[1].split('\n情', 1)[0]
        self.assertIn(r'\textit{dzieṅ} ‘accept or receive’', request)
        self.assertIn(r'\textit{tshieṅX} ‘request, ask or seek an audience’', request)
        self.assertIn(r'\textit{dzieṅH} ‘invite;', request)

    def test_chapter_nine_keeps_eye_and_water_glosses_with_their_cuts(self):
        eyes, water = self.entry('09-30').split('\n瞑', 1)[1].split('\n溟', 1)
        self.assertIn(r'\textit{meṅ} ‘close the eyes’', eyes)
        self.assertIn(r'\textit{menH} ‘dizzy, in 瞑眩’', eyes)
        self.assertIn(r'\textit{meṅX} ‘a great expanse of water, as for preceding 瀴’', water)

    def test_chapter_ten_keeps_the_four_clause_head_cuts_distinct(self):
        clause = self.entry('10-01').split('\n鉤', 1)[0]
        self.assertIn(r'\textit{kiuH} ‘a clause or textual division’', clause)
        self.assertIn(r'\textit{kuw} ‘curved;', clause)
        self.assertIn(r'\textit{giu} ‘in 冤句, a county in Caozhou’', clause)
        self.assertIn(r'\textit{kuwH} ‘manage, in 句當;', clause)

    def test_chapter_ten_distinguishes_target_arrowhead_and_fitted_arrow(self):
        target, arrow = self.entry('10-06').split('\n鍭', 1)
        self.assertIn('also an archery target', target)
        self.assertIn(r'\textit{ḫuw} ‘an arrowhead’', arrow)
        self.assertIn(r'\textit{ḫuwH} ‘an arrow with a metal head and trimmed feathers’', arrow)

    def test_chapter_ten_separates_later_and_kinship_readings(self):
        later = self.entry('10-08')
        self.assertIn(r'\textit{ḫuwH} ‘in 先後, wives of brothers, as in 娣姒’', later)
        self.assertIn(r'\textit{ḫuwX} ‘behind or later, as in 先後’', later)

    def test_chapter_ten_keeps_measure_and_ladle_glosses_distinct(self):
        measure, ladle = self.entry('10-13').split('\n枓', 1)
        self.assertIn(r'\textit{tuwX} ‘a handled measure of ten 升’', measure)
        self.assertIn(r'\textit{ciuX} ‘a ladle for dipping water’', ladle)
        self.assertIn(r'\textit{tuwX} ‘a square wooden block at the top of a column’', ladle)

    def test_chapter_ten_distinguishes_the_two_net_cuts(self):
        nets = self.entry('10-19').split('\n罜', 1)[1].split('\n注', 1)[0]
        self.assertIn(r'\textit{ciuH} ‘a small net’', nets)
        self.assertIn(r'\textit{duwk} ‘a fishing net, in 罜䍡’', nets)

    def test_chapter_ten_distinguishes_attested_snail_from_inherited_query(self):
        snail = self.entry('10-23').split('\n蝓', 1)[1].split('\n輸', 1)[0]
        self.assertIn(r'\textit{yiu} ‘a snail, in 𧓗蝓’', snail)
        self.assertIn('źiu\tdzyu\tCHECK RMC EADING 0125r;', snail)

    def test_chapter_ten_keeps_frequency_distinct_from_the_counting_cuts(self):
        counting = self.entry('10-29').split('\n數', 1)[1]
        self.assertIn(r'\textit{ṣiuH} ‘numbers or calculation’', counting)
        self.assertIn(r'\textit{ṣiuX} ‘count or reckon’', counting)
        self.assertIn(r'\textit{ṣaewk} ‘frequent’', counting)

    def test_chapter_ten_separates_the_exact_vessel_and_motion_cuts(self):
        vessel = self.entry('10-30').split('\n盨', 1)[1]
        self.assertIn(r'\textit{siuX};', vessel)
        self.assertIn(r'\textit{ṣiəX} ‘a vessel for carrying', vessel)
        motion = self.entry('10-33')
        self.assertIn(r'\textit{tsuwX} ‘hasten or run’', motion)
        self.assertIn(r'\textit{tsuwH} ‘go at speed’', motion)

    def test_chapter_ten_keeps_the_mixing_spelling_distinct_from_the_urination_cut(self):
        old_man = self.entry('10-37')
        variant = old_man.split('\n𣸈', 1)[1].split(r'\begin{itemize}', 1)[0]
        water = old_man.split('\n溲', 1)[1].split('\n獀', 1)[0]
        self.assertIn(r'\textit{ṣiuwX} ‘mix flour with liquid, a quoted spelling of 溲’', variant)
        self.assertNotIn(r'\textit{ṣiuw}', variant)
        self.assertIn(r'\textit{ṣiuw} ‘urinate’', water)
        self.assertIn(r'\textit{ṣiuwX} ‘mix flour with liquid, in 溲麪’', water)

    def test_chapter_ten_separates_railing_support_from_the_two_raft_cuts(self):
        giving = self.entry('10-39')
        support = giving.split('\n柎', 1)[1].split('\n跗', 1)[0]
        raft = giving.split('\n泭', 1)[1].split('\n坿', 1)[0]
        self.assertIn(r'\textit{piu} ‘the foot of a railing or support’', support)
        self.assertIn(r'\textit{phiu} ‘a small wooden raft’', raft)
        self.assertIn(r'\textit{biu} ‘bubbles or foam on the water; also a raft’', raft)

    def test_chapter_ten_restores_the_two_covering_cuts_without_a_root(self):
        covering = self.entry('10-41')
        self.assertIn(r'\huge{𠔼}', covering)
        self.assertIn(r'\textit{muwH} ‘cover over with another layer’', covering)
        self.assertIn(r'\textit{mawX} ‘cover over with another layer’', covering)
        self.assertIn('Leave the historical root open.', covering)

    def test_chapter_eleven_distinguishes_the_horn_from_the_title(self):
        horn = self.entry('11-02')
        self.assertIn(r'\textit{luwk} ‘in 角里先生, one of the Four Hoary Elders’', horn)
        shell = self.entry('11-03').split(r'\par ', 1)[0]
        self.assertIn(r'\textit{khaewk} ‘a hard outer shell or armour; also strike downwards’', shell)
        self.assertNotIn('\n㺉', shell)
        self.assertNotIn('\n𡉉', shell)

    def test_chapter_eleven_preserves_the_exact_horse_and_stretch_cuts(self):
        group = self.entry('11-21')
        for reading in ('suwX', 'siəwṅX'):
            self.assertIn(r'\textit{' + reading + '} ‘of a horse, run while shaking the bit’', group)
        self.assertIn(r'\textit{ṭhik} ‘stretch or spread open’', group)

    def test_chapter_twelve_separates_the_received_fight_and_window_spellings(self):
        fighting = self.entry('12-03')
        inherited, received = fighting.split('\n閧', 1)
        exact = received.split('\n烘', 1)[0]
        self.assertIn('\n鬨', inherited)
        self.assertNotIn('‘armed fighting’', inherited)
        self.assertIn(r'\textit{ḫaewṅH} ‘fight or contend’', exact)
        self.assertIn(r'\textit{ḫuwṅH} ‘armed fighting’', exact)
        window = self.entry('12-19')
        self.assertIn(r'\textit{tṣhaewṅ} ‘an opening in a roof, written 囪 in the received head’', window)
        self.assertIn(r'\textit{tshuwṅ} ‘a chimney flue, written 囪 in the received head’', window)

    def test_chapter_twelve_keeps_separate_down_and_cover_readings(self):
        grass = self.entry('12-16')
        self.assertIn(r'\textit{ñiəwṅ} ‘the appearance of grass growing’', grass)
        self.assertNotIn('‘fine down', grass)
        self.assertIn(
            r'\textit{ñiəwṅX} ‘fine down on a bird, as for preceding 𣭲’',
            self.entry('12-17'),
        )
        cover = self.entry('12-27')
        cloth = cover.split('\n幪', 1)[1].split('\n矇', 1)[0]
        self.assertIn(r'\textit{muwṅ} ‘cover or shelter; also a clothing cover’', cloth)
        self.assertNotIn(r"\textit{muwṅX} ‘cover", cloth)

    def test_chapter_thirteen_retains_zhou_overlay_and_comparison_list(self):
        zhou = self.entry('13-26')
        self.assertIn(r'\textit{ciuwX};', zhou)
        robe = zhou.split('\n裯', 1)[1].split('\n凋', 1)[0]
        self.assertIn(r'\textit{ḍiuw} ‘an unlined coverlet’', robe)
        self.assertIn(r'\textit{ḍiu} ‘an unlined garment’', robe)
        self.assertIn(r'\item 爤 lanH', zhou)
        self.assertNotIn(r'\end{document}', zhou)

    def test_chapter_thirteen_distinguishes_insect_and_waterfowl_cuts(self):
        spear = self.entry('13-76')
        insect = spear.split('\n蝥', 1)[1].split('\n鍪', 1)[0]
        for reading in ('miuw', 'maew', 'miu', 'miuH'):
            self.assertIn(r'\textit{' + reading + '} ‘', insect)
        duck = spear.split('\n鶩', 1)[1].split(r'\begin{itemize}', 1)[0]
        self.assertIn(r'\textit{muwk} ‘a kind of duck’', duck)
        self.assertIn(r'\textit{miuH} ‘a kind of bird’', duck)

    def test_chapter_fourteen_keeps_the_place_reading_and_glossless_checked_cut(self):
        place = self.entry('14-01').split('\n浩\n', 1)[1].split(r'\par ', 1)[0]
        self.assertIn(r'\textit{kəp} ‘in 浩亹, a place name’', place)
        cover = self.entry('14-23').split('\n覆', 1)[1].split(r'\par ', 1)[0]
        self.assertIn('\n' + r'\textit{phik};' + '\n', cover)

    def test_chapter_fifteen_distinguishes_surrender_and_the_two_wheat_cuts(self):
        surrender = self.entry('15-02').split('\n洚', 1)[0]
        self.assertIn(r'\textit{haewṅ} ‘submit or surrender’', surrender)
        self.assertIn(r'\textit{kaewṅH} ‘go down, fall or return’', surrender)
        wheat = self.entry('15-14').split('\n麷', 1)[1].split(r'\par ', 1)[0]
        self.assertIn(r'\textit{phiuwṅ} ‘boiled wheat’', wheat)
        self.assertIn(r'\textit{phiuwṅH} ‘parched wheat’', wheat)

    def test_chapter_sixteen_separates_the_three_karlgren_1244_tables(self):
        lamb = self.entry('16-02').split(r'\par ', 1)[0]
        brain = self.entry('16-28').split(r'\par ', 1)[0]
        noise = self.entry('16-29').split(r'\par ', 1)[0]
        self.assertIn(r'\huge{羔}', lamb)
        self.assertNotIn('\n腦', lamb)
        self.assertIn(r'\huge{惱}', brain)
        self.assertIn(r'\textit{nawH} ‘in the obscure gloss 優皮’', brain)
        self.assertNotIn('羔', brain)
        self.assertIn(r'\huge{呶}', noise)
        self.assertIn(r'\textit{ṇaew} ‘be troubled in mind’', noise)
        self.assertNotIn('腦', noise)

    def test_chapter_sixteen_keeps_the_two_pole_cuts_with_shao(self):
        shao = self.entry('16-22')
        pole = shao.split('\n箾', 1)[1]
        self.assertIn(r'\textit{sew} ‘in a dance;', pole)
        self.assertIn(r'\textit{ṣaewk} ‘strike with a pole;', pole)
        self.assertNotIn('\n箾', self.entry('16-33'))

    def test_chapter_seventeen_distinguishes_the_river_and_urine_witnesses(self):
        weak = self.entry('17-09')
        drown = weak.split('\n溺', 1)[1].split('\n嫋', 1)[0]
        self.assertIn(r'\textit{nek} ‘sink or drown in water;', drown)
        self.assertIn(r'\textit{ñiak} ‘a river from Longdao Mountain', drown)
        self.assertNotIn(r"\textit{newH} ‘", drown)
        self.assertIn(r'\textit{newH} ‘urine; urinate’', self.entry('17-10'))

    def test_chapter_seventeen_keeps_the_rice_and_white_stone_heads_separate(self):
        section = self.entry('17-11')
        chisel, rice = section.split('\n糳', 1)
        self.assertIn(r'\textit{tsak} ‘as in 白石鑿鑿', chisel)
        self.assertTrue(rice.startswith('\n' + r'\textit{tsak} ‘finely hulled rice’'))

    def test_chapter_eighteen_keeps_the_comparative_and_received_ji_forms(self):
        section = self.entry('18-03')
        self.assertIn(r'\textit{kje}', section)
        self.assertIn(r"\textit{kie} ‘a horse's tether or bridle’", section)
        self.assertIn(r'\textit{la} ‘a bird net;', self.entry('18-10'))

    def test_chapter_eighteen_distinguishes_fork_and_field_implement(self):
        hands, implement = self.entry('18-14').split('\n杈\n', 1)
        self.assertIn(r'\textit{tṣhae} ‘cross or clasp the hands’', hands)
        self.assertIn(r'\textit{tṣheaH} ‘an implement for leveling a field', implement)
        self.assertNotIn('\n杈\n', self.entry('18-13'))

    def test_chapter_nineteen_keeps_exact_pistil_and_doubt_heads_distinct(self):
        doubt, hanging, clustered, flower = re.split(r'\n[繠蕊蘂]\n', self.entry('19-20'), maxsplit=3)
        self.assertIn(r'\textit{tsiwe} ‘good;', doubt)
        self.assertIn(r'\textit{dziweX} ‘doubt or be uncertain’', doubt)
        self.assertIn(r'\textit{swaX} ‘doubt in one', doubt)
        self.assertIn(r'\textit{ñiwiyX}', hanging)
        self.assertIn(r'\textit{ñiwiyX}', clustered)
        self.assertIn(r'\textit{ñiweX} ‘the inner portion of a flower', flower)
        self.assertNotIn(r'\textit{ñiwiyX}', flower)

    def test_chapter_nineteen_keeps_the_rare_head_and_received_wasp_cuts(self):
        entry = self.entry('19-18')
        self.assertIn(r'\includegraphics[width=9mm]{U+26760.png}', entry)
        wasp = entry.split('\n蠃', 1)[1].split('\n羸', 1)[0]
        self.assertIn(r'\textit{lwaX} ‘a small-waisted wasp', wasp)
        self.assertIn(r'\textit{lwa} ‘a shellfish', wasp)

    def test_chapter_nineteen_keeps_the_exact_bowing_graph_inside_its_branch(self):
        entry = self.entry('19-21')
        bow, legacy = entry.split(r'\item {\Large{夎}}', 1)[1].split('\n蓌', 1)
        self.assertIn(r'\textit{tswaH} ‘bow improperly', bow)
        self.assertIn(r'\textit{tswəyH} ‘depart from proper form in bowing', bow)
        self.assertIn(r'\textit{tṣaeH}', legacy)
        self.assertNotIn('\n夎\n', entry)

    def test_chapter_twenty_keeps_fanqie_and_textual_comparisons_distinct_for_yi(self):
        frame = self.entry('20-06')
        self.assertIn(r'\textit{ṅieyH} ‘in 何帠', frame)
        self.assertIn(r'\textit{ṅeyH} ‘a rule or method’', frame)
        self.assertIn('a textual error for 臬 standing for 寱', frame)
        self.assertNotIn(r'\textit{ṅeyH}', self.entry('20-13'))

    def test_chapter_twenty_distinguishes_the_ancestral_name_from_the_exact_qi_cuts(self):
        contract = self.entry('20-01')
        self.assertIn(r'\textit{khiɨt} ‘in the name 契丹’', contract)
        self.assertNotIn(r'\textit{siet} ‘a kind of insect', contract)
        steal, ancestor = self.entry('20-11').split('\n禼\n', 1)
        self.assertIn(r'\textit{tshet} ‘steal; also shallow’', steal)
        self.assertIn(r'\textit{siet} ‘a kind of insect; also the name of a Shang ancestor’', ancestor)

    def test_chapter_twenty_one_places_both_bowl_spellings_in_the_numbered_table(self):
        primary, alternate = self.entry('21-32').split('\n盋\n', 1)
        self.assertIn(r'\textit{pat} ‘a bowl or vessel’', primary)
        self.assertIn(r'\textit{pat} ‘a bowl or vessel, as for preceding 鉢’', alternate)
        self.assertIn(r'\gsclink{33-27}', alternate)
        comparison = self.entry('33-27')
        self.assertIn(r'\gsclink{21-32}', comparison)
        self.assertNotIn(r'\textit{pat}', comparison)

    def test_chapter_twenty_one_distinguishes_the_punishment_and_raft_readings(self):
        foliage, raft = self.entry('21-33').split('\n筏\n', 1)
        self.assertIn(r'\textit{biət} ‘grow luxuriantly’', foliage)
        self.assertIn(r'\textit{biət} ‘a large raft, as opposed to a small 桴’', raft)
        self.assertIn(r'\textit{pat} ‘a small raft, in 箄筏’', raft)
        self.assertIn(r'\textit{biət} ‘a penalty;', self.entry('21-34'))

    def test_chapter_twenty_one_keeps_disputed_eye_cut_separate_from_secure_readings(self):
        section = self.entry('21-38')
        self.assertIn(r'\huge{𥄎}', section)
        for reading in ('hyiwet', 'miət', 'hwik'):
            self.assertIn(rf'\textit{{{reading}}} ‘signal to someone by raising the eyes’', section)
        self.assertIn('七役 is transmitted', section)
        self.assertIn('correction 火役', section)

    def test_chapter_twenty_two_keeps_water_flow_and_the_river_name_separate(self):
        flow, river = self.entry('22-04').split('\n汨', 1)
        self.assertIn(r'\textit{ḫwit} ‘water flowing', flow)
        self.assertIn(r'\textit{kwət} ‘immerse or sink', flow)
        self.assertIn(r'\textit{mek} ‘a river name', river)
        self.assertNotIn(r'\textit{kwət}', river)

    def test_chapter_twenty_two_restores_both_spellings_of_the_weak_head(self):
        primary, alternate = self.entry('22-15').split('\n𢚃\n', 1)
        self.assertIn(r'\huge{劣}', primary)
        self.assertIn(r'\textit{liwet} ‘weak, inferior', primary)
        self.assertIn(r'\textit{liwet} ‘weak or inferior, as for preceding 劣’', alternate)
        self.assertIn(r'\gsclink{22-14}', alternate)

    def test_chapter_twenty_three_keeps_the_three_sunlight_witnesses_distinct(self):
        body = self.entry('23-19')
        self.assertIn(r'\textit{ḫenX} ‘the appearance of the sun coming out’', body)
        self.assertIn(r'\textit{nenH} ‘sunlight’', body)
        self.assertIn(r'\textit{ḫenH} ‘sunlight (later Jiyun cut)’', body)
        self.assertIn('Jiyun 形甸 cut', body)

    def test_chapter_twenty_three_restores_the_independent_roof_head(self):
        body, commentary = self.entry('23-30').split(r'\par ', 1)
        self.assertIn(r'\huge{宀}', body)
        self.assertIn(r'\textit{myien} ‘a deep or recessed house’', body)
        self.assertNotIn('綿', body)
        self.assertNotIn('面', body)
        self.assertIn(r'\gsclink{23-29}', commentary)
        self.assertIn(r'\gsclink{23-31}', commentary)

    def test_chapter_twenty_four_restores_the_two_standalone_tables(self):
        look = self.entry('24-04')
        self.assertIn(r'\huge{看}', look)
        self.assertIn(r'\textit{khan} ‘look or see’', look)
        self.assertIn(r'\textit{khanH} ‘look, with a cross-reference', look)
        child, note = self.entry('24-06').split(r'\par ', 1)
        self.assertIn(r'\huge{囝}', child)
        self.assertIn(r'\textit{kienX} ‘child or son in Min (Jiyun)’', child)
        self.assertNotIn('月', child)
        self.assertIn(r'月 (\gsclink{22-08})', note)

    def test_chapter_twenty_four_keeps_the_checked_judicial_variant(self):
        section = self.entry('24-17')
        witness = section.split('\n𤅊\n', 1)[1].split(r'\begin', 1)[0]
        self.assertIn(r'\textit{ṅiet} ‘adjudicate a lawsuit, as for preceding 讞’', witness)
        self.assertNotIn(r'\textit{ṅienX}', witness)
        self.assertIn(r'\textit{sa} ‘in 獻罇', section)

    def test_shrike_series_distinguishes_the_specified_head_and_variant(self):
        dog, birds = self.entry('08-06').split('\n鶪', 1)
        exact, variant = birds.split('\n鵙', 1)
        self.assertIn(r'\textit{kwek} ‘a dog looking; also a kind of ape’', dog)
        self.assertIn(r'\textit{hwek} ‘the appearance of a dog looking’', dog)
        self.assertIn('in the received spelling', exact)
        self.assertIn('in the printed variant spelling', variant)
        self.assertIn(r'\textit{khwek} ‘still or silent’', variant)

    def test_chapter_eight_keeps_yokes_and_obstruction_under_distinct_graphs(self):
        yoke, obstruction = self.entry('08-04').split('\n軶', 1)[1].split('\n阸', 1)
        self.assertIn(r'\textit{qeak} ‘the yoke of a vehicle’', yoke)
        self.assertIn(r'\textit{qeaH} ‘block;', obstruction)
        self.assertIn(r'\textit{qeak} ‘obstruct or confine;', obstruction)
        hanging = self.entry('08-05').split('\n縊', 1)[1].split('\n隘', 1)[0]
        self.assertIn(r'\textit{qeyH} ‘hang oneself’', hanging)
        self.assertIn(r'\textit{qyieH} ‘die by hanging oneself’', hanging)

    def test_chapter_eight_distinguishes_the_vessel_and_vehicle_cuts(self):
        locality = self.entry('08-02').split('\n搹', 1)[0]
        self.assertIn(r'\textit{keak} ‘a county, ford or surname;', locality)
        self.assertIn(r'\textit{lek} ‘a three-legged cooking vessel’', locality)
        vehicles = self.entry('08-01').split('\n轚', 1)[1].split('\n繫', 1)[0]
        self.assertIn(r'\textit{keyH} ‘boats and vehicles proceeding in order’', vehicles)
        self.assertIn(r'\textit{kek} ‘boats and vehicles’', vehicles)

    def test_mie_keeps_the_surname_distinct_from_the_later_glance(self):
        surname, commentary = self.entry('07-34').split(r'\par ', 1)
        self.assertIn(r'\textit{myaeX} ‘a surname described as non-Chinese’', surname)
        self.assertNotIn('squinting', surname)
        self.assertIn('not squinting', commentary)

    def test_mai_keeps_buying_and_selling_at_distinct_cuts(self):
        buy, sell = self.entry('07-33').split('\n賣\n', 1)
        self.assertIn(r'\textit{meaX} ‘buy or purchase’', buy)
        self.assertIn(r'\textit{meaH} ‘sell or put goods out’', sell)

    def test_mi_keeps_the_received_sheep_and_surname_glosses(self):
        mi = self.entry('07-32')
        self.assertIn(r'\textit{myieX} ‘bleat, of a sheep; also a Chu surname, written 羋', mi)
        self.assertNotIn('bear', mi.split(r'\par ', 1)[0])

    def test_mi_distinguishes_the_bow_water_and_fawn_glosses(self):
        bow, water = self.entry('07-31').split('\n渳', 1)
        water, fawn = water.split('\n麛', 1)
        self.assertIn(r'\textit{myieX} ‘a bow tip; also stop or subside’', bow)
        self.assertIn(r'\textit{myieX} ‘the appearance of water;', water)
        self.assertIn(r'\textit{mey} ‘a young deer’', fawn)

    def test_bi_keeps_the_later_gloss_with_the_printed_comparison(self):
        bi = self.entry('07-30')
        self.assertIn(r'\textit{pyie} ‘vulva; a vernacular word’', bi)
        self.assertIn('not an exact Guangyun head', bi)

    def test_bei_distinguishes_the_coffin_cuts_from_the_wine_vessel(self):
        bei = self.entry('07-29')
        vessels = bei.split('\n椑', 1)[1].split('\n捭', 1)[0]
        self.assertIn(r'\textit{bey} ‘a round wine vessel’', vessels)
        self.assertIn(r'\textit{byiek} ‘a coffin’', vessels)
        self.assertIn(r'\textit{bek} ‘a large coffin’', vessels)
        self.assertIn(r'\textit{pyiyX} ‘the outer thigh’', bei)

    def test_si_keeps_stripping_and_the_untroubled_readings_distinct(self):
        si = self.entry('07-27')
        clothing = si.split('\n褫', 1)[1].split('\n篪', 1)[0]
        self.assertIn(r'\textit{ṭhiX} ‘remove or strip off clothing’', clothing)
        self.assertIn(r'\textit{ṭhieX} ‘clothing or padding uneven to one side’', clothing)
        untroubled = si.split('\n㥴', 1)[1].split(r'\par ', 1)[0]
        self.assertIn(r'\textit{yie} ‘untroubled, in 忯㥴’', untroubled)
        self.assertIn(r'\textit{yieX} ‘untroubled’', untroubled)

    def test_ci_distinguishes_the_asterism_and_beak_cuts(self):
        ci = self.entry('07-25')
        beak = ci.split('\n觜', 1)[1].split('\n㧘', 1)[0]
        self.assertIn(r'\textit{tsie} ‘an asterism’', beak)
        self.assertIn(r'\textit{tsiwe} ‘an asterism, in the corrected small rhyme’', beak)
        self.assertIn(r'\textit{tsiweX} ‘a beak’', beak)
        self.assertIn(r'\textit{gieH} ‘pile up or accumulate’', ci)

    def test_li_keeps_sprinkling_separate_from_sun_exposure(self):
        li = self.entry('07-21')
        sprinkling = li.split('\n灑', 1)[1].split('\n躧', 1)[0]
        exposure = li.split('\n曬', 1)[1].split(r'\par ', 1)[0]
        self.assertIn(r'\textit{ṣaeX} ‘sprinkle water’', sprinkling)
        self.assertIn(r'\textit{ṣeaX} ‘sprinkle water; also a large zither’', sprinkling)
        self.assertIn(r'\textit{ṣieH} ‘expose to the sun’', exposure)
        self.assertIn(r'\textit{ṣeaH} ‘expose to the sun’', exposure)

    def test_er_distinguishes_exact_glosses_from_comparisons(self):
        er = self.entry('07-20')
        self.assertIn(r'\textit{ñieX} ‘you;', er)
        self.assertIn(r'\textit{ṇeaX} ‘breast or milk’', er)
        water = er.split('\n瀰', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn(r'\textit{myie} ‘the appearance of a great expanse of water’', water)
        self.assertIn(r'\textit{myieX} ‘swollen water, in the cited ode’', water)
        self.assertIn(r'\textit{neyX} ‘flowing water’', water)
        spellings = er.split('\n𤣔', 1)[1].split(r'\begin{itemize}', 1)[0]
        self.assertNotIn('autumn hunt', spellings.split('\n獮', 1)[0])
        self.assertIn('autumn hunt', spellings.split('\n獮', 1)[1])

    def test_zhi_restores_the_independent_xiezhi_head(self):
        animal = self.entry('07-17')
        self.assertIn(r'\huge{廌}', animal)
        self.assertIn(r'\textit{ḍieX} ‘the fabulous animal 解廌', animal)
        self.assertIn(r'\textit{ḍeaX} ‘the fabulous animal 解廌', animal)

    def test_wu_separates_the_two_yan_words_and_marks_the_yu_comparison(self):
        body = self.entry('01-28').split(r'\par ', 1)[0]
        self.assertRegex(body, r'\\textit\{・iəH\} ‘satiate, compared with 飫’')
        plant = body.split('\n菸', 1)[1].split('% Proposed additions', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)\}', plant), ['・iə', '・iəH'])
        self.assertIn('wilt or wither', plant)
        self.assertIn('a malodorous herb', plant)

    def test_yu_keeps_both_walking_cuts_and_glosses_both_rain_blocks(self):
        yu = self.entry('01-25').split('\n踽', 1)[1].split('\n瑀', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)\}', yu), ['kiuX', 'khiuX'])
        rain = self.entry('01-26')
        for gloss in [r'\textit{ḫiuH} ‘rain or fall', r'\textit{ḫiuX} ‘rain, as a noun’']:
            self.assertEqual(rain.count(gloss), 2)

    def test_yu_distinguishes_exact_water_graphs_and_feather_readings(self):
        particle = self.entry('01-23').split(r'\par ', 1)[0]
        water = particle.split('\n汙', 1)[1].split('\n污', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)\}', water),
                         ['・wae', 'ḫiu', '・uH'])
        self.assertRegex(particle, r'汚\n[^\n]+\n\\textit\{・u\} ‘stagnant water')
        feather = self.entry('01-24').split('\n栩', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)\}', feather), ['ḫiuX', 'ḫiuH'])

    def test_kua_distinguishes_four_crossing_cuts_and_level_hollowing(self):
        body = self.entry('01-22').split('\n跨', 1)[1]
        cross, rest = body.split('\n荂', 1)
        hollow = rest.split('\n刳', 1)[1].split('\n郀', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)\}', cross),
                         ['khuH', 'khwae', 'khwaeX', 'khwaeH'])
        self.assertRegex(hollow, r'\\textit\{khu\} ‘cut open')
        self.assertNotRegex(hollow, r'\\textit\{khuH\} ‘cut open')

    def test_qu_keeps_both_glance_cuts_and_a_departing_fear_reading(self):
        body = self.entry('01-20').split(r'\par ', 1)[0]
        head, branch = body.split(r'\item {\Large{瞿}}', 1)
        self.assertEqual(re.findall(r'\\textit\{([^}]+)\}', head), ['kiuH', 'kiu'])
        fear = branch.split('\n懼', 1)[1].split('\n癯', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)\}', fear), ['giuH'])

    def test_ju_separates_the_tree_cut_and_two_image_readings(self):
        body = self.entry('01-19').split(r'\par ', 1)[0]
        tree = body.split('\n柜', 1)[1].split('\n蚷', 1)[0]
        self.assertIn(r'\textit{kiəX} ‘a tree, in 柜柳’', tree)
        self.assertNotIn(r'\textit{kiuX}', tree)
        image = body.split(r'{U+29C24.png}', 1)[1].split(r'\item', 1)[0]
        self.assertIn(r'\textit{giuX} ‘black millet for making sacrificial wine’', image)
        self.assertIn(r'\textit{giəX} ‘black millet for brewing’', image)

    def test_tiger_group_keeps_glosses_across_the_four_source_blocks(self):
        body = self.entry('01-18').split(r'\par ', 1)[0]
        self.assertIn(r'\textit{hu} ‘the markings of a tiger’', body)
        self.assertIn(r'\includegraphics[width=8mm]{U+271A8.png}', body)
        self.assertIn(r'\textit{lu} ‘a food vessel, a spelling of 𧇄’', body)
        self.assertIn(r'\textit{khiə} ‘a large mound’', body)
        self.assertIn(r'\includegraphics[width=4.5mm]{U+25CA4.png}', body)
        self.assertIn(r'\textit{chiəH} ‘a place or location’', body)

    def test_hu_separates_the_roar_from_the_call_and_water_derivatives(self):
        body = self.entry('01-17').split(r'\par ', 1)[0]
        lips = body.split(r'\item {\Large{虖}}', 1)[1].split('\n嘑', 1)[0]
        self.assertIn(r'\textit{ḫu} ‘sigh or exclaim’', lips)
        self.assertIn(r'\textit{hiu} ‘the roar of a tiger’', lips)
        additions = body.rsplit(r'\item {\Large{虖}}', 1)[1]
        self.assertIn(r'\textit{huH} ‘cry or shout, also written 呼’', additions)
        self.assertIn(r'\textit{hu} ‘the Hutuo River', additions)

    def test_xia_keeps_the_season_distinct_from_the_hall_and_voice_words(self):
        body = self.entry('01-15').split(r'\par ', 1)[0]
        head, rest = body.split('\n廈', 1)
        self.assertIn(r'\textit{ḫaeH} ‘summer’', head)
        self.assertIn(r'\textit{ḫaeX} ‘great; also the Xia names’', head)
        hall, voice = rest.split('\n嗄\n', 1)
        self.assertIn(r'\textit{ḫaeX} ‘a house or hall, a variant of 廈’', hall)
        self.assertEqual(re.findall(r'\\textit\{([^}]+)\}', voice), ['qaeyH', 'ṣaeH'])

    def test_xia_distinguishes_the_plant_senses_at_the_two_qian_cuts(self):
        body = self.entry('01-14').split(r'\par ', 1)[0]
        head, plant = body.split('\n芐', 1)
        self.assertIn(r'\textit{ḫaeX} ‘the bottom or below', head)
        self.assertIn(r'\textit{ḫaeH} ‘a rush or sedge, glossed 蒲苹’', plant)
        self.assertIn(r'\textit{ḫuX} ‘Rehmannia, glossed 地黃’', plant)

    def test_jia_distinguishes_the_borrowing_and_reed_expansions(self):
        body = self.entry('01-12').split(r'\par ', 1)[0]
        loan = body.split('\n假', 1)[1].split('\n嘏', 1)[0]
        self.assertIn(r'\textit{kaeX} ‘temporarily; borrow', loan)
        self.assertIn(r'\textit{kaeH} ‘borrow or grant', loan)
        reed = body.split('\n葭', 1)[1].split('\n豭', 1)[0]
        self.assertIn(r'\textit{kae} ‘a reed', reed)
        self.assertIn(r'\textit{ḫae} ‘a lotus leaf', reed)

    def test_zhu_distinguishes_departing_head_from_voiced_derivatives(self):
        body = self.entry('01-09').split(r'\par ', 1)[0]
        head, rest = body.split('\n醵', 1)
        self.assertIn(r'\textit{kiəH} ‘an animal like a dog or macaque', head)
        self.assertIn(r'\textit{giəX} ‘a large boar’', head)
        self.assertNotIn(r'\textit{giəH}', head)
        self.assertIn(r'\textit{giəH} ‘collect money for drinking’', rest.split('\n據', 1)[0])
        branch = rest.split(r'\item {\Large{遽}}', 1)[1].split(r'\item {\Large{劇}}', 1)[0]
        self.assertIn(r'\textit{giə} ‘a coarse mat, in 籧篨’', branch)
        self.assertIn(r'\textit{kiəX} ‘a round bamboo basket', branch)

    def test_hu_keeps_the_bird_and_employment_readings_under_gu(self):
        body = self.entry('01-06').split(r'\par ', 1)[0]
        bird = body.split(r'\item {\Large{雇}}', 1)[1].split('\n顧', 1)[0]
        self.assertRegex(bird, r"\\textit\{kuH\} [^\n]+hire[^\n]+\n\\textit\{ḫuX\} [^\n]+seasonal bird")
        branch = body.split(r'\item {\Large{扈}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertRegex(branch, r'\n滬\n[^\n]+\n\\textit\{ḫuX\} [^\n]+Xuanhu')
        self.assertIn('\n簄\n', branch)

    def test_ge_readings_and_boat_variant(self):
        body = self.entry('19-01')
        self.assertEqual(body.count('U+2299A.png'), 1)
        hua = body.split('划\t%hua2', 1)[1].split('U+2299A.png', 1)[0]
        self.assertIn(r"\textit{ḫwae} ‘propel a boat’", hua)
        self.assertIn(r"\textit{kwaX} ‘cut; reap’", hua)
        self.assertIn(r"\textit{kwaH} ‘sickle’", hua)
        self.assertIn(
            r"\textit{ḫwaeX} ‘strike the ankle’",
            body.split('U+2299A.png', 1)[1].split('% Proposed additions', 1)[0],
        )
        self.assertIn(
            '找\n' + r'{\large{\textsuperscript{ten·}ray}},'
            + '\n' + r"\textit{ḫwae} ‘propel a boat with a pole’",
            body,
        )

    def test_ge_dagger_axe_bird_and_water_name(self):
        body = self.entry('19-01').split(r'\par ', 1)[0]
        self.assertIn(r"\textit{kwa} ‘a dagger-axe’", body.split('划\t', 1)[0])
        bird, water = body.split('\n𩾷\n', 1)[1].split('\n㳀\n', 1)
        self.assertIn(r"\textit{kwa} ‘a kind of bird’", bird)
        self.assertIn(r"\textit{kwaH} ‘the name of a watercourse’", water)

    def test_qu_keeps_open_and_checked_readings_outside_he(self):
        body = self.entry('01-08').split(r'\par ', 1)[0]
        self.assertIn(r'\textit{khiəX} ‘remove, get rid of’', body)
        self.assertIn(r'\textit{khiəH} ‘go away, depart’', body)
        mouth = body.split('\n呿\n', 1)[1].split('\n胠\n', 1)[0]
        self.assertIn(r'\textit{khia} ‘open the mouth’', mouth)
        self.assertIn(r'\textit{khiəH} ‘open the mouth’', mouth)
        self.assertIn(r'\textit{khiaep} ‘a sound made in sleep’', mouth)
        chest = body.split('\n胠\n', 1)[1].split('\n㰦\n', 1)[0]
        self.assertIn(r'\textit{khiəH} ‘the side or ribs’', chest)
        self.assertIn(r'\textit{khiaep} ‘in 胠篋', chest)
        self.assertNotIn('\n胠\n', self.entry('35-21').split(r'\par ', 1)[0])

    def test_qu_direct_members_keep_their_distinct_readings(self):
        body = self.entry('01-08').split(r'\par ', 1)[0]
        yawn = body.split('\n㰦\n', 1)[1].split('\n抾\n', 1)[0]
        self.assertIn(r'\textit{khia} ‘yawn with the mouth open’', yawn)
        self.assertIn(r'\textit{khiəH} ‘yawn with the mouth open’', yawn)
        fish = body.split('\n魼\n', 1)[1].split('\n㭕\n', 1)[0]
        self.assertIn(r'\textit{khiə} ‘a flatfish’', fish)
        self.assertIn(r'\textit{thap} ‘a flatfish, also called 鰈’', fish)
        self.assertNotIn('\n𠳌\n', body)

    def test_checked_qu_graphs_distinguish_jie_and_he_members(self):
        body = self.entry('35-21').split(r'\par ', 1)[0]
        main, he = body.split(r'\item {\Large{盍}}', 1)
        sewing = main.split('\n𦀖\n', 1)[1].split('\n蜐\n', 1)[0]
        for reading in ('qiep', 'kiep', 'kiaep'):
            self.assertIn(r'\textit{' + reading + '}', sewing)
        self.assertNotIn('\n𦀖\n', he)
        speech = he.split('\n𧪞\n', 1)[1].split('\n𣩄\n', 1)[0]
        self.assertIn(r'\textit{swit} ‘quiet’', speech)
        self.assertIn(r'\textit{ḫap} ‘quiet’', speech)
        self.assertIn(r'\textit{kap} ‘talkative’', speech)
        self.assertNotIn('\n䵽\n', body)
        coverage = he.split(r'\item {\Large{蓋}}', 1)[1]
        cover, door = coverage.split(r'\item {\Large{闔}}', 1)
        self.assertIn('\n壒\n', cover)
        self.assertIn(r'\textit{qayH} ‘dust’', cover)
        self.assertIn('\n𨶩\n', door)
        self.assertNotIn('\n𨶩\n', cover)

    def test_ke_reading_glosses_follow_the_inherited_graphs(self):
        body = self.entry('18-01')
        speech = body.split('\n呵\t', 1)[1].split('\n阿\t', 1)[0]
        self.assertIn(r'\textit{ha} ‘reprimand’', speech)
        self.assertIn(r'\textit{haH} ‘breathe out’', speech)
        self.assertNotIn(r'\textit{ḫa}', speech)
        utensil = body.split('\n攲\t', 1)[1].split('\n觭\t', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', utensil), ['khie', 'kie', 'kieX'])
        horse = body.split('\n騎\t', 1)[1].split('\n錡\t', 1)[0]
        self.assertIn(r'\textit{gieH} ‘ride; also a surname’', horse)

    def test_ke_direct_candidates_keep_separate_dictionarial_readings(self):
        body = self.entry('18-01').split(r'\par ', 1)[0]
        laughing = body.split('\n㰤\n', 1)[1].split('\n䯊\n', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', laughing), ['haX', 'haH', 'khaeH'])
        axle = body.split('\n軻\n', 1)[1].split('\n鈳\n', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', axle), ['kha', 'khaX', 'khaH'])
        self.assertNotIn('\n哿\n', body)
        self.assertNotIn('\n𠳌\n', body)

    def test_ke_derived_phonetics_keep_their_own_children(self):
        body = self.entry('18-01').split('% Proposed additions', 1)[1]
        qi = body.split(r'\item {\Large{奇}}', 1)[1].split(r'\item {\Large{阿}}', 1)[0]
        yi = qi.split(r'\item {\Large{旖}}', 1)[1]
        self.assertIn('\n檹\n', yi)
        self.assertIn('\n𩕲\n', yi)
        self.assertNotIn('\n漪\n', qi)
        self.assertIn('\n漪\n', body.split(r'\item {\Large{猗}}', 1)[1])
        shoreline = qi.split('\n碕\n', 1)[1].split('\n躸\n', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', shoreline), ['gie', 'khie', 'giɨy', 'khieX'])

    def test_jia_distinguishes_the_rack_cangue_and_sleeve_spellings(self):
        body = self.entry('18-04').split(r'\par ', 1)[0]
        cangue = body.split('\n枷\t', 1)[1].split('\n珈\t', 1)[0]
        self.assertIn(r'\textit{kae} ‘a cangue;', cangue)
        self.assertIn(r'\textit{gia} ‘a cangue or penal restraint’', cangue)
        self.assertIn(r'\textit{kaeH} ‘a rack (a spelling of 架)’', cangue)
        sleeve = body.split(r'\item {\Large{賀}}', 1)[1]
        self.assertIn('\n𧝂\n', sleeve)
        self.assertIn(r'\textit{ḫaH} ‘the sleeve at the armpit, also written 袔’', sleeve)

    def test_qu_places_the_inherited_hou_reading_with_shu_not_yu(self):
        body = self.entry('10-10')
        yu, shu = body.split('\n樞\t', 1)
        yu = yu.split('\n饇\t', 1)[1]
        shu = shu.split('\n貙\t', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', yu), ['・iuH'])
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', shu), ['chiu', '・uw'])

    def test_qu_and_ou_keep_immediate_phonetics_and_distinct_rhyme_witnesses(self):
        qu = self.entry('10-10')
        ou = self.entry('10-11')
        self.assertIn('\n櫙\n', qu.split(r'\item {\Large{蓲}}', 1)[1])
        self.assertIn('\n藕\n', ou.split(r'\item {\Large{耦}}', 1)[1])
        fish = ou.split('\n鰅\n', 1)[1].split('\n㷒\n', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', fish), ['ṅiəwṅ', 'ṅiu'])

    def test_ruan_and_xu_distinguish_the_two_spellings_and_their_attestations(self):
        ruan, xu = self.entry('25-35'), self.entry('10-31')
        self.assertIn('\n㨎\n', ruan)
        self.assertNotIn('\n擩\n', ruan)
        self.assertIn('\n瓀\n', xu)
        ru = xu.split('\n擩\n', 1)[1].split('\n嚅\n', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', ru), ['ñiwiy', 'ñiuX', 'ñiuH', 'nuwH', 'ñiwet'])

    def test_xu_keeps_the_river_readings_and_the_foreleg_distinct(self):
        body = self.entry('10-31')
        river = body.split('\n濡\t', 1)[1].split('\n𣽉\t', 1)[0]
        self.assertIn(r'\textit{ñiu} ‘moisten or soak; also the name of a river in Zhuo’;', river)
        self.assertIn(r'\textit{nwan} ‘the name of a river in Zhuo’;', river)
        leg = body.split('\n臑\t', 1)[1].split('\n襦\t', 1)[0]
        self.assertIn(r'\textit{ñiu} ‘tender or soft’;', leg)
        self.assertIn(r'\textit{nawH} ‘the upper joint of the foreleg’;', leg)
        self.assertIn(r'\textit{ñiu} ‘a short coat; also written 𧝄’;', body)

    def test_ruan_retains_open_nasal_and_checked_witnesses_separately(self):
        body = self.entry('25-35')
        re_reading = r'\\textit\{([^}]+)}'
        rang = body.split('\n陾\n', 1)[1].split('\n餪\n', 1)[0]
        lie = body.split('\n㼲\n', 1)[1].split('\n䓴\n', 1)[0]
        self.assertEqual(re.findall(re_reading, rang), ['ñi', 'nuwX', 'ñiṅ'])
        self.assertEqual(re.findall(re_reading, lie), ['liep', 'lep'])

    def test_gan_distinguishes_the_yan_branch_and_retains_immediate_phonetics(self):
        body = self.entry('36-02')
        gan, yan = body.split(r'\item {\Large{嚴}}', 1)
        self.assertIn(r'{\large{kam₂}},', gan)
        self.assertIn('\n瞰\n' + r'{\large{\textsuperscript{ocul·}kam}},', gan)
        kan = gan.split(r'\item {\Large{闞}}', 1)[1]
        self.assertIn(r"\textit{xaemH} ‘the sound of a dog’", kan)
        self.assertIn('\n矙\n' + r'{\large{\textsuperscript{ocul·}kam}},', kan)
        yan_peak = yan.split(r'\item {\Large{巖}}', 1)[1]
        self.assertIn('\n𡆑\n' + r'{\large{\textsuperscript{or·}ṅram}},', yan_peak)
        self.assertIn(r'under \gsclink{01-15}', body)

    def test_wu_keeps_the_prohibitive_and_banner_as_independent_headings(self):
        prohibitive, banner = self.entry('30-19'), self.entry('30-20')
        self.assertIn(r'\textoversetlarge{30-19}{\huge{勿}}', prohibitive)
        self.assertIn(r'\textit{miut} ‘do not; not’', prohibitive)
        self.assertNotIn('\n物\n', prohibitive)
        self.assertIn(r'\textoversetlarge{30-20}{\huge{勿}}', banner)
        self.assertIn(r'\textit{miut} ‘a district banner with three streamers’', banner)
        self.assertIn('\n物\n', banner)
        hu = banner.split(r'\item {\Large{忽}}', 1)[1]
        self.assertIn('\n惚\n', hu.split(r'\item {\Large{㫚}}', 1)[0])

    def test_mo_and_wu_distinguish_the_two_words_written_with_the_same_graph(self):
        mo, wu = self.entry('30-18'), self.entry('30-20')
        self.assertIn('\n歾\n' + r'{\large{mut}},' + '\n' + r'\textit{mwət} ‘die; come to an end’', mo)
        self.assertIn('\n歾\n' + r'{\large{mut}},' + '\n' + r'\textit{miunX} ‘cut (a spelling of 刎)’', wu)

    def test_jie_keeps_the_credential_spellings_separate_from_ji(self):
        jie, ji = self.entry('29-30'), self.entry('05-26')
        self.assertIn(r'\textit{dzet} ‘lofty or rugged, of a mountain’', jie)
        self.assertIn('\n𢎛\n', jie)
        self.assertIn('\n卪\n', jie)
        self.assertNotIn('\n卽\n', jie)
        spelling = ji.split('\n卽\n', 1)[1].split('\n蝍', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', spelling), ['tsik', 'tsit'])

    def test_jie_retains_three_readings_of_the_li_graph_under_the_comb(self):
        body = self.entry('29-30')
        li = body.split(r'\item {\Large{櫛}}', 1)[1].split('\n楖\n', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', li), ['tṣit', 'tsit', 'tsik'])

    def test_qin_assigns_the_rising_reading_to_the_exact_guangyun_graph(self):
        body = self.entry('38-27')
        soak = body.split(r'\item {\Large{浸}}', 1)[1].split(r'\item {\Large{寢}}', 1)[0]
        self.assertIn(r'\textit{tshim} ‘in 浸淫, spread gradually’', soak)
        spellings = soak.split('\n寖\n', 1)[1]
        normalized, witness = spellings.split('\n𡩻\n', 1)
        readings = r'\\textit\{([^}]+)}'
        self.assertEqual(re.findall(readings, normalized), ['tsim', 'tsimH'])
        self.assertEqual(re.findall(readings, witness.split('\n𥧲\n', 1)[0]), ['tsimX'])

    def test_qin_distinguishes_the_seal_sleep_spelling_from_the_sickbed_word(self):
        body = self.entry('38-27').split(r'\par ', 1)[0]
        self.assertNotIn('𠎶', body)
        self.assertNotIn('蘉', body)
        self.assertIn('\n𡪢\n', body)
        self.assertRegex(body, r"\n𡬓\n[^\n]+\n\\textit\{tshimX} ‘lie ill in bed’")

    def test_xi_keeps_the_rhinoceros_separate_from_the_tarry_family(self):
        xi, rhinoceros = self.entry('26-16'), self.entry('26-33')
        self.assertIn(r'\textoversetlarge{26-16}{\huge{屖}}', xi)
        self.assertIn(r'\textit{sey} ‘rhinoceros; also a surname’', rhinoceros)
        self.assertNotIn('\n墀\n', rhinoceros)
        chi = xi.split(r'\item {\Large{遟}}', 1)[1].split(r'\item {\Large{墀}}', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', chi), ['ḍiy', 'ḍiyH', 'ḍiy', 'ḍiyH'])
        self.assertIn(r'\textit{ḍiyH} ‘wait for’', chi)

    def test_gui_keeps_the_two_checked_readings_with_their_exact_graphs(self):
        body = self.entry('26-10')
        horse = body.split('\n騤\n', 1)[1].split('\n𠊾\n', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', horse), ['giwiy', 'kwet'])
        gate = body.split(r'\item {\Large{闋}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertRegex(gate, r"\\textit\{khwet} ‘finish or come to an end’;\n𦘍\n[^\n]+\n\\textit\{ṅwaet}")
        water = body.split('\n湀\n', 1)[1].split(r'\begin{itemize}', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', water),
                         ['khwey', 'giwiyX', 'kiwiyX', 'khwet', 'kwey'])

    def test_qi_does_not_transfer_readings_between_similar_spellings(self):
        wife, equal = self.entry('26-26'), self.entry('26-27')
        roost = wife.split(r'\item {\Large{棲}}', 1)[1].split(r'\end{itemize}', 1)[0]
        tree, variant = roost.split('\n栖\n', 1)
        readings = r'\\textit\{([^}]+)}'
        self.assertEqual(re.findall(readings, tree), ['sey'])
        self.assertEqual(re.findall(readings, variant), ['sey', 'seyH'])
        self.assertNotIn('\n𨹷\n', wife)
        self.assertEqual(equal.count('\n𨹷\n'), 1)
        self.assertEqual(equal.count('\n𪗍\n'), 1)
        climb = equal.split('\n𨹷\n', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertEqual(re.findall(readings, climb), ['tsey'])
        self.assertIn('\\textit{tsheyH};\n凄\n', wife)

    def test_xian_keeps_the_rain_spellings_and_garment_readings_distinct(self):
        body = self.entry('36-21').split(r'\par ', 1)[0]
        readings = r'\\textit\{([^}]+)}'
        self.assertIn(r'\item {\Large{韱}}' '\n' r'{\large{sam\textsuperscript{˸porr}}}', body)
        rain = body.split(r'\item {\Large{𩃔}}', 1)[1]
        base, extended = rain.split('\n𩆷\n', 1)
        self.assertEqual(re.findall(readings, base), ['tsiem', 'ṣeam', 'siem'])
        self.assertEqual(re.findall(readings, extended), ['ṣeam', 'siem', 'tsiem', 'ṣiem'])
        garment = body.split('\n襳\n', 1)[1].split('\n㡨\n', 1)[0]
        self.assertEqual(re.findall(readings, garment), ['ṣim', 'siem', 'ṣiem'])
        self.assertIn(r'\textit{siem} ‘a short jacket’', garment)

    def test_snake_spellings_do_not_take_the_insect_reading(self):
        hui, chong = (self.entry(series).split(r'\par ', 1)[0]
                      for series in ('27-19', '27-20'))
        head, rain = hui.split('\n𩄁\n', 1)
        readings = r'\\textit\{([^}]+)}'
        self.assertEqual(re.findall(readings, head), ['hiwɨyX', 'xweay', 'hwəy'])
        self.assertIn(r'\textit{hiwɨyX} ‘thunder’', rain)
        self.assertEqual(re.findall(readings, chong), ['hiwɨyX'])
        insect = self.entry('15-07').split(r'\item {\Large{虫}}', 1)[1]
        self.assertIn(r'\textit{ḍiuwṅ}', insect.split(r'\item ', 1)[0])

    def test_pan_retains_three_head_readings_and_two_bamboo_senses(self):
        body = self.entry('24-48').split(r'\par ', 1)[0]
        readings = r'\\textit\{([^}]+)}'
        head = body.split('\n𦨗\n', 1)[0]
        self.assertEqual(re.findall(readings, head), ['ban', 'pan', 'paen'])
        trap = body.split('\n䈲\n', 1)[1].split('\n𤠍\n', 1)[0]
        self.assertIn(r'\textit{ban} ‘bamboo strips’', trap)
        self.assertIn(r'\textit{pan} ‘a funnel-shaped fish trap’', trap)
        basin = body.split(r'\item {\Large{槃}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn('\n盤\n', basin)
        self.assertIn('\n鎜\n', basin)

    def test_bian_keeps_the_clapping_sweeping_and_flying_readings(self):
        body = self.entry('24-55').split(r'\par ', 1)[0]
        clapping = body.split(r'\item {\Large{拚}}', 1)[1].split('\n抃\n', 1)[0]
        self.assertRegex(clapping, r"\\textit\{bienH} ‘clap")
        self.assertRegex(clapping, r"\\textit\{piun} ‘sweep")
        self.assertRegex(clapping, r"\\textit\{phiən} ‘fly")
        animal = body.split('\n犿\n', 1)[1].split('\n笇\n', 1)[0]
        self.assertIn(r'\textit{hwan} ‘a wild pig', animal)
        self.assertIn(r'\textit{phiən} ‘turn circuitously', animal)

    def test_man_keeps_the_resin_reading_distinct_from_the_tree_readings(self):
        body = self.entry('24-57').split(r'\par ', 1)[0]
        readings = r'\\textit\{([^}]+)}'
        tree = body.split('\n樠\n', 1)[1].split('\n䤍\n', 1)[0]
        self.assertEqual(re.findall(readings, tree), ['man', 'mwən', 'miən', 'manH'])
        self.assertIn(r'\textit{manH} ‘resin or sap seeping out', tree)
        waterless = body.split('\n𢟮\n', 1)[1].split(r'\begin{itemize}', 1)[0]
        self.assertEqual(re.findall(readings, waterless), ['manX'])
        distressed = body.split('\n懣\n', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertEqual(re.findall(readings, distressed), ['mwənX', 'manX', 'mwənH'])

    def test_wei_keeps_the_two_mountain_spellings_and_their_own_readings(self):
        body = self.entry('28-09').split(r'\par ', 1)[0]
        readings = r'\\textit\{([^}]+)}'
        mountain = body.split(r'\item {\Large{嵔}}', 1)[1]
        tall, bend = mountain.split('\n㟪\n', 1)
        self.assertEqual(re.findall(readings, tall), ['qiwɨy', 'qiwɨyX', 'qwəyX'])
        self.assertEqual(re.findall(readings, bend), ['qiwɨyX', 'qwəyX', 'qiwɨy', 'qwəy'])
        water = body.split('\n隈\n', 1)[1].split('\n煨\n', 1)[0]
        self.assertEqual(re.findall(readings, water), ['qwəy', 'qwəyH'])

    def test_bo_distinguishes_the_blowing_and_disorder_readings(self):
        body = self.entry('30-13').split(r'\par ', 1)[0]
        readings = r'\\textit\{([^}]+)}'
        puff = body.split('\n哱\n', 1)[1].split('\n㛘\n', 1)[0]
        self.assertIn(r"\textit{phwət} ‘the sound of blowing’", puff)
        self.assertEqual(re.findall(readings, puff), ['phwət', 'bwət', 'bwəyH', 'pwəyH'])
        dust = body.split('\n𡋯\n', 1)[1].split('\n馞\n', 1)[0]
        self.assertEqual(re.findall(readings, dust), ['bwət'])
        growth = body.split('\n悖\n', 1)[0]
        self.assertIn(r"\textit{phiut} ‘of vegetation, luxuriant’", growth)
        branch = body.split(r'\item {\Large{㪍}}', 1)[1]
        self.assertIn('\n𢠜\n', branch)
        self.assertIn('\n𦸦\n', branch)

    def test_fu_retains_literal_fei_graphs_and_reading_specific_senses(self):
        body = self.entry('30-16').split(r'\par ', 1)[0]
        lung = body.split('\n肺\n', 1)[1].split('\n杮\n', 1)[0]
        self.assertIn(r"\textit{phiəyH} ‘the lungs,", lung)
        self.assertIn(r"\textit{phayH} ‘of leafy growth,", lung)
        self.assertIn(r"\textit{bayH} ‘of leafy growth,", lung)
        self.assertNotIn('\n柿\n', body)
        self.assertIn('\n霈\n', body.split(r'\item {\Large{沛}}', 1)[1])

    def test_wu_keeps_the_two_reading_groups_on_exact_graphs(self):
        body = self.entry('31-10').split(r'\par ', 1)[0]
        readings = r'\\textit\{([^}]+)}'
        for graph, next_graph in [('扤', '杌'), ('軏', '屼')]:
            member = body.split(f'\n{graph}\n', 1)[1].split(f'\n{next_graph}\n', 1)[0]
            self.assertCountEqual(re.findall(readings, member), ['ṅwət', 'ṅiwət'])
        variant = body.split('\n𧿁\n', 1)[1]
        self.assertEqual(re.findall(readings, variant), ['ṅiwət', 'ṅwət'])
        nose = body.split('\n鼿\n', 1)[1].split('\n䑢\n', 1)[0]
        self.assertIn(r"\textit{ṅwət} ‘the nose’", nose)
        self.assertIn(r"\textit{hwəy} ‘of a pig, root up the ground’", nose)

    def test_ren_keeps_readings_with_their_own_graphic_branches(self):
        body = self.entry('32-28').split(r'\par ', 1)[0]
        kindness, grain = body.split(r'\item {\Large{仁}}', 1)[1].split(r'\item {\Large{年}}', 1)
        grain, numeral = grain.split(r'\item {\Large{千}}', 1)
        self.assertIn('\n忎\n', kindness)
        self.assertIn('\n芢\n', kindness)
        self.assertNotIn('\n𡰥\n', kindness)
        locality = grain.split('\n𨚶\n', 1)[1]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', locality), ['nen', 'neṅ'])
        grass = numeral.split('\n芊\n', 1)[1].split('\n谸\n', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', grass), ['tshen', 'tshenH'])

    def test_xie_does_not_transfer_slap_readings_to_the_other_spelling(self):
        body = self.entry('35-04').split(r'\par ', 1)[0]
        checked = body.split('\n拹\n', 1)[1].split('\n𣢩\n', 1)[0]
        readings = r'\\textit\{([^}]+)}'
        self.assertEqual(re.findall(readings, checked), ['xiaep'])
        branch = body.split(r'\item {\Large{脅}}', 1)[1]
        chest = branch.split('\n𣣲\n', 1)[0]
        self.assertEqual(re.findall(readings, chest), ['xiaep', 'xiaemH'])
        variant = branch.split('\n搚\n', 1)[1]
        self.assertEqual(re.findall(readings, variant), ['ləp', 'lap', 'xiaep'])

    def test_yan_keeps_the_level_contentment_and_departing_satiety_readings(self):
        body = self.entry('36-10').split(r'\par ', 1)[0]
        branch = body.split(r'\item {\Large{厭}}', 1)[1]
        press = branch.split('\n懕\n', 1)[0]
        self.assertIn(r"\textit{qyiem} ‘be tranquil or contented’", press)
        self.assertIn(r"\textit{qyiemH} ‘be satisfied; have enough’", press)
        nightmare = branch.split('\n魘\n', 1)[1].split('\n厴\n', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', nightmare), ['qyiemX', 'qyiep'])
        pressure = branch.split('\n壓\n', 1)[1]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', pressure), ['qaep'])

    def test_you_image_retains_its_three_readings(self):
        body = self.entry('18-09')
        self.assertEqual(body.count('U+28811.png'), 1)
        readings = body.split('U+28811.png', 1)[1].split(r'\begin{itemize}', 1)[0]
        self.assertIn(r"\textit{yie} ‘clear liquid of thin gruel; drink alcohol’", readings)
        self.assertIn(r"\textit{śie} ‘clear liquid of gruel’", readings)
        self.assertIn(r"\textit{da} ‘become flushed from drinking’", readings)

    def test_xi_keeps_exact_checked_readings_without_absorbing_the_inverted_family(self):
        body, commentary = self.entry('37-12').split(r'\par ', 1)
        readings = r'\\textit\{([^}]+)}'
        firefly = body.split('\n熠\n', 1)[1].split('\n褶\n', 1)[0]
        self.assertEqual(re.findall(readings, firefly), ['yip', 'hip'])
        speech = body.split('\n謵\n', 1)[1].split('\n槢\n', 1)[0]
        self.assertEqual(re.findall(readings, speech), ['zip', 'tshiep', 'ṭhiep'])
        meat = body.split('\n䐲\n', 1)[1].split('\n㗩\n', 1)[0]
        self.assertIn(r"\textit{ḍiep} ‘thinly sliced meat, a spelling of 䐑’", meat)
        self.assertNotRegex(body, r'\n[榻蹋]\n')
        self.assertIn('K. 628 group (35-07)', commentary)

    def test_nian_separates_the_dental_and_labial_finals(self):
        body = self.entry('38-24').split(r'\par ', 1)[0]
        readings = r'\\textit\{([^}]+)}'
        mouth = body.split('\n唸\n', 1)[1].split('\n惗\n', 1)[0]
        self.assertEqual(re.findall(readings, mouth), ['tenH', 'temH'])
        plant = body.split('\n菍\n', 1)[1].split('\n𩐭\n', 1)[0]
        self.assertEqual(re.findall(readings, plant), ['net', 'nep'])
        food = body.split('\n䭃\n', 1)[1].split('\n淰\n', 1)[0]
        self.assertIn(r"\textit{nep} ‘a cake, also written 𪌿’", food)
        speech = body.split('\n諗\n', 1)[1].split('\n𦁤\n', 1)[0]
        self.assertEqual(re.findall(readings, speech), ['śimX', 'ñimX'])

    def test_san_keeps_exact_witnesses_and_the_grain_graph_under_zan(self):
        body = self.entry('38-29').split(r'\par ', 1)[0]
        readings = r'\\textit\{([^}]+)}'
        head = body.split('\n曑\n', 1)[0]
        self.assertEqual(re.findall(readings, head), ['śim', 'tshəm', 'tṣhim', 'sam', 'tshəmH'])
        trees = body.split('\n槮\n', 1)[1].split('\n驂\n', 1)[0]
        self.assertEqual(re.findall(readings, trees), ['ṣim', 'tṣhim', 'ṣimX', 'səmX'])
        spelling = body.split(r'\item {\Large{篸}}', 1)[1].split(r'\end{itemize}', 1)[0]
        tall_grain = spelling.split('\n𥤇\n', 1)[1]
        self.assertIn(r"\textit{tṣhim} ‘tall, of a grain plant’", tall_grain)
        unfilled = body.split('\n穇\n', 1)[1].split('\n墋\n', 1)[0]
        self.assertEqual(re.findall(readings, unfilled), ['ṣam', 'tṣhim'])

    def test_bian_distinguishes_the_bridle_strap_and_popular_speech_spelling(self):
        body, commentary = self.entry('23-28').split(r'\par ', 1)
        readings = r'\\textit\{([^}]+)}'
        head = body.split('\n辨\n', 1)[0]
        self.assertEqual(re.findall(readings, head), ['pienX', 'bienX'])
        distinguish = body.split('\n辨\n', 1)[1].split('\n辧\n', 1)[0]
        self.assertEqual(re.findall(readings, distinguish), ['bienX', 'beanH', 'phenH'])
        variant = body.split(r'\item {\Large{辯}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn('\n𧦪\n', variant)
        self.assertIn('stand between the two halves', commentary)

    def test_lian_distinguishes_the_lotus_and_place_name_and_two_animal_senses(self):
        body = self.entry('24-32').split(r'\par ', 1)[0]
        lotus = body.split('\n蓮\n', 1)[1].split('\n僆\n', 1)[0]
        self.assertIn(r"\textit{len} ‘the fruit of the lotus’", lotus)
        self.assertIn(r"\textit{lienX} ‘in the county name 蓮芍’", lotus)
        animals = body.split('\n僆\n', 1)[1].split('\n嗹\n', 1)[0]
        self.assertIn(r"\textit{lenH} ‘a young chicken’", animals)
        self.assertIn(r"\textit{lienX} ‘twin offspring of an animal’", animals)

    def test_guan_keeps_the_bow_word_and_the_nested_huan_readings(self):
        body = self.entry('25-03').split(r'\par ', 1)[0]
        head = body.split('\n毌\n', 1)[0]
        readings = r'\\textit\{([^}]+)}'
        self.assertEqual(re.findall(readings, head), ['kwan', 'kwanH', 'kwaenH', 'qwaen'])
        self.assertIn(r"\textit{qwaen} ‘draw a bow, a spelling of 彎’", head)
        chuan = body.split(r'\item {\Large{串}}', 1)[1]
        huan = chuan.split(r'\item {\Large{患}}', 1)[1].split(r'\end{itemize}', 1)[0]
        beast = huan.split('\n䍺\n', 1)[1].split('\n槵\n', 1)[0]
        self.assertEqual(re.findall(readings, beast), ['hwaen', 'hwaenH', 'hwanH'])
        self.assertIn('\n𢠶\n', huan)

    def test_wan_keeps_the_exact_graphs_and_separate_jiyun_readings(self):
        body = self.entry('25-16').split(r'\par ', 1)[0]
        readings = r'\\textit\{([^}]+)}'
        head = body.split('\n紈\n', 1)[0]
        self.assertEqual(re.findall(readings, head), ['hwan', 'hwanH'])
        self.assertIn("a spelling of 垸", head)
        curved = body.split('\n骫\n', 1)[1].split('\n汍\n', 1)[0]
        self.assertEqual(re.findall(readings, curved), ['qiweX', 'qiweH'])
        pellet = body.split('\n䎠\n', 1)[1].split('\n肒\n', 1)[0]
        self.assertEqual(re.findall(readings, pellet), ['ñi', 'hwan', 'nwa', 'nwaH'])
        self.assertNotIn('\n𠷏\n', body)

    def test_yan_keeps_the_two_headwords_and_the_exact_renamed_spellings(self):
        body = self.entry('25-29').split(r'\par ', 1)[0]
        self.assertIn(r"\textit{yiwenX} ‘mud in a mountain ravine’", body)
        yan = body.split(r'\item {\Large{兗}}', 1)[1]
        self.assertIn(r"\textit{yiwenX} ‘the province of Yanzhou; also a surname’", yan)
        plant = yan.split('\n𦳆\n', 1)[1].split('\n𩘍\n', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', plant), ['yiwenX', 'giwenX'])
        self.assertIn(r"\textit{źiwen} ‘a boat, a spelling of 船’", body)
        for graph in ('沇', '抁'):
            self.assertNotIn(f'\n{graph}\n', body)
            self.assertIn(f'\n{graph}', self.entry('34-23'))

    def test_suan_keeps_the_counting_readings_and_the_received_compound_tree(self):
        body = self.entry('25-43').split(r'\par ', 1)[0]
        head = body.split('\n匴\n', 1)[0]
        readings = r'\\textit\{([^}]+)}'
        self.assertEqual(re.findall(readings, head), ['swanX', 'swanH', 'dzwanX', 'siwenX'])
        usurp = body.split(r'\item {\Large{篡}}', 1)[1].split(r'\item ', 1)[0]
        drink = usurp.split('\n𤂳\n', 1)[1]
        self.assertEqual(re.findall(readings, drink), ['tshiweyH', 'siwenH'])
        grains = body.split('\n𥣚\n', 1)[1].split('\n𨏉\n', 1)[0]
        self.assertEqual(re.findall(readings, grains), ['dzwan', 'tswanX'])

    def test_ji_keeps_both_tree_readings_and_the_exact_flesh_spelling(self):
        body = self.entry('26-08').split(r'\par ', 1)[0]
        tree = body.split('\n机\n', 1)[1].split('\n飢\n', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', tree), ['kiyX', 'kiy'])
        self.assertIn("a kind of tree resembling an elm", tree)
        flesh = body.split(r'\item {\Large{肌}}', 1)[1]
        self.assertIn(r"\textit{kiy} ‘flesh, a spelling of 肌’", flesh)
        self.assertIn('\n𩨒\n', flesh)
        self.assertNotIn('\n𨸔\n', body)

    def test_yi_keeps_medical_yi_separate_and_nests_the_two_written_branches(self):
        body = self.entry('26-12').split(r'\par ', 1)[0]
        self.assertIn(r"\textit{qeyH} ‘a case for bows, crossbows or arrows’", body)
        prudent, strike = body.split(r'\item {\Large{殹}}', 1)
        self.assertIn('\n嫕\n', prudent)
        self.assertIn('\n嫛\n', strike)
        wing = strike.split(r'\item {\Large{翳}}', 1)[1]
        self.assertIn('\n蘙\n', wing)
        self.assertIn('\n蠮\n', wing)
        silk = strike.split('\n繄\n', 1)[1].split('\n鷖\n', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', silk), ['qey', 'qeyH'])
        self.assertIn(r'\textit{qi}', self.entry('04-22'))

    def test_li_distinguishes_the_ritual_vessel_and_body_reading_groups(self):
        body = self.entry('26-23').split(r'\par ', 1)[0]
        self.assertIn(r"\textit{leyX} ‘a ritual vessel’", body)
        leather = body.split('\n䪆\n', 1)[1].split('\n䌡\n', 1)[0]
        self.assertIn(r"\textit{ṭheyX} ‘soft or pliant, in 䪆𩋪’", leather)
        variant = body.split(r'\item {\Large{體}}', 1)[1]
        self.assertIn('\n軆\n', variant)
        self.assertIn(r"\textit{ṭheyX} ‘a popular spelling of 體", variant)
        self.assertNotIn('\n鄷\n', body)

    def test_yi_preserves_exact_cry_graphs_and_the_screen_reading(self):
        body = self.entry('27-05').split(r'\par ', 1)[0]
        support, grief = body.split(r'\item {\Large{依}}', 1)[1].split(r'\item {\Large{哀}}', 1)
        self.assertIn(r"\textit{qiɨyX} ‘something to lean against; in 斧依", support)
        self.assertIn('\n㥋\n', support)
        self.assertNotIn('\n偯\n', support)
        self.assertIn('\n偯\n', grief)
        cover = grief.split('\n㕈\n', 1)[1]
        for form in ('qiɨyX', 'qəyX', 'qwəyH'):
            self.assertIn(rf'\textit{{{form}}}', cover)

    def test_wei_distinguishes_the_plant_readings_and_the_voiceless_branch(self):
        body = self.entry('27-18')
        plant = body.split('\n薇\n', 1)[1].split('\n䉠\n', 1)[0]
        self.assertIn(r"\textit{miɨy} ‘an edible plant with leaves like beans’", plant)
        self.assertIn(r"\textit{miy} ‘the plant called 垂水 in the Erya’", plant)
        pennant = body.split(r'\item {\Large{徽}}', 1)[1].split('\n幑\n', 1)[1]
        self.assertIn(r"\textit{hiwɨy} ‘a banner or pennant’", pennant)
        self.assertIn('季庚子問於孔子', body)

    def test_hui_separates_the_broom_boat_tool_and_snow_words(self):
        body = self.entry('29-10')
        self.assertIn(r"\textit{ḫiweyH} ‘dry in the sun, written 熭 in the Hanshu’", body)
        old_broom = body.split('\n𥱵\n', 1)[1].split(r'\item', 1)[0]
        self.assertIn(r"\textit{ziweyH} ‘a broom, an old spelling of 篲’", old_broom)
        self.assertNotIn(r'\textit{zip}', old_broom)
        boat_tool = self.entry('37-12').split('\n𥱵\n', 1)[1]
        self.assertIn(r"\textit{zip} ‘a tool for repairing boats", boat_tool)
        self.assertIn('\n䨮\n' + r'{\large{\textsuperscript{pluv˸}sot}},', body)

    def test_er_keeps_the_two_readings_of_the_hand_compound(self):
        body = self.entry('29-28').split(r'\par ', 1)[0]
        branch = body.split(r'\item {\Large{貳}}', 1)[1]
        hand = branch.split('\n𢴧\n', 1)[1].split(r'\item', 1)[0]
        for form in ('ḍiyH', 'ñiyH'):
            self.assertIn(rf"\textit{{{form}}} ‘be equivalent to or correspond to’", hand)
        oily = branch.split(r'\item {\Large{膩}}', 1)[1]
        self.assertIn('\n𦡸\n', oily)
        self.assertIn(r"\textit{ṇiyH} ‘oily, a spelling of 膩", oily)

    def test_gu_distinguishes_the_bird_dig_and_slippery_readings(self):
        body = self.entry('31-01')
        bird, dig = body.split('\n鶻\n', 1)[1].split('\n搰\n', 1)
        for form in ('hweat', 'hwət', 'kwət'):
            self.assertIn(rf'\textit{{{form}}}', bird)
        dig = dig.split('\n猾\n', 1)[0]
        self.assertIn(r"\textit{hwət} ‘dig up or dig out’", dig)
        self.assertIn(r"\textit{khwət} ‘dig out; exert oneself", dig)
        self.assertIn(r"\textit{kwət} ‘facetious or witty, in 滑稽’", body)
        tooth_family = body.split(r'\item {\Large{䶤}}', 1)[1]
        self.assertIn(r'\textsuperscript{dent·}', tooth_family)
        tooth = tooth_family.split('\n𩪲\n', 1)[1]
        self.assertIn(r"\textit{ḫeat} ‘a gnawing sound’", tooth)

    def test_wei_stomach_distinguishes_the_two_wind_readings(self):
        body, commentary = self.entry('31-05').split(r'\par ', 1)
        wind = body.split('\n䬑\n', 1)[1].split('\n𢯮\n', 1)[0]
        self.assertIn(r"\textit{hiwɨyH} ‘a strong wind’", wind)
        self.assertIn(r"\textit{ḫiut} ‘the sound of wind’", wind)
        sigh = body.split('\n喟\n', 1)[1].split('\n㥜\n', 1)[0]
        self.assertIn(r'\textit{khweayH}', sigh)
        self.assertIn(r'\textit{khwiyH}', sigh)
        self.assertNotIn('嘳', body)
        self.assertIn('嘳 also writes the sigh word', commentary)

    def test_kun_distinguishes_the_three_readings_of_the_hand_compound(self):
        body = self.entry('34-09')
        hand = body.split('\n捆\n', 1)[1].split('\n稇\n', 1)[0]
        self.assertIn(r"\textit{khwənX} ‘beat woven material", hand)
        self.assertIn(r"\textit{khwənH} ‘bind together, as a bundle of arrows’", hand)
        self.assertIn(r"\textit{hwən} ‘push by hand", hand)
        wood = body.split(r'\item {\Large{梱}}', 1)[1].split('\n閫\n', 1)[0]
        self.assertIn(r"\textit{khwənX} ‘a wooden door stop or threshold’", wood)
        self.assertIn(r"\textit{ṅwən} ‘a tree name", wood)

    def test_chun_separates_the_season_and_the_two_hair_readings(self):
        body = self.entry('34-19')
        head = body.split('\n旾\n', 1)[0]
        self.assertIn(r"\textit{chiwin} ‘spring, the first season", head)
        self.assertIn(r"\textit{chiwinX} ‘arise or appear", head)
        hair = body.split('\n鬊\n', 1)[1].split('\n䐏\n', 1)[0]
        self.assertIn(r"\textit{śiwinH} ‘dishevelled hair’", hair)
        self.assertIn(r"\textit{chiwinX} ‘dishevelled hair’", hair)
        self.assertIn(r"\textit{chiwinX} ‘blow or puff out breath’", body)

    def test_jia_distinguishes_the_signature_fence_and_checking_words(self):
        body = self.entry('35-02')
        press = body.split('\n押\n', 1)[1].split('\n庘\n', 1)[0]
        self.assertIn(r"\textit{qaep} ‘sign or authenticate a document’", press)
        self.assertIn(r"\textit{kaep} ‘a fence or wall’", press)
        self.assertIn(r"\textit{ḫaep} ‘check or put in order", press)
        ducks = body.split(r'\item {\Large{鴨}}', 1)[1].split(r'\item', 1)[0]
        self.assertIn('\n𪀌\n' + r'{\large{\textsuperscript{av·}kap}},', ducks)
        self.assertIn('\n𩿼\n' + r'{\large{\textsuperscript{av˸}kap}},', ducks)
        self.assertNotIn('𪁗', ducks)

    def test_nie_separates_the_surname_from_whispering_and_she_at_ease(self):
        body, commentary = self.entry('35-13').split(r'\par ', 1)
        head = body.split('\n躡\n', 1)[0]
        self.assertIn(r"\textit{ṇiep} ‘a surname", head)
        self.assertIn(r"\textit{ñiep} ‘whisper in someone's ear’", head)
        she = body.split('\n攝\n', 1)[1].split('\n灄\n', 1)[0]
        self.assertIn(r"\textit{śiep} ‘grasp or hold", she)
        self.assertIn(r"\textit{nep} ‘settled or at ease", she)
        self.assertNotIn('慴', body.replace('懾慴', ''))
        self.assertIn('under its actual 習 phonetic', commentary)

    def test_qie_keeps_the_ritual_spelling_and_the_three_rain_readings(self):
        body = self.entry('35-15')
        join = body.split('\n接\n', 1)[1].split('\n椄\n', 1)[0]
        self.assertIn(r"\textit{tsiep} ‘meet, join", join)
        self.assertIn(r"\textit{ṣaep} ‘a coffin ornament, a spelling of 翣’", join)
        rain = body.split('\n霎\n', 1)[1].split('\n𤗈\n', 1)[0]
        for form in ('ṣiep', 'ṣeap', 'ṣaep'):
            self.assertIn(rf'\textit{{{form}}}', rain)
        self.assertIn('\n霎\n' + r'{\large{\textsuperscript{pluv˸}srap}},', body)

    def test_chan_keeps_both_hare_readings_and_the_exact_sluice_variant(self):
        body, commentary = self.entry('36-23').split(r'\par ', 1)
        head = body.split('\n儳\n', 1)[0]
        self.assertIn(r"\textit{dẓeam} ‘a cunning hare’", head)
        self.assertIn(r"\textit{dẓaem} ‘a cunning hare’", head)
        sluice = body.split(r'\item {\Large{欃}}', 1)[1]
        tree, variant = sluice.split('\n㸥\n', 1)
        self.assertIn(r"\textit{dẓeam} ‘another name for the 檀 tree’", tree)
        self.assertIn(r"\textit{dẓaemH} ‘a sluice gate", variant)
        self.assertNotIn(r'\textit{dẓeam}', variant.split(r'\item', 1)[0])
        self.assertNotIn('\n嶃\n', body)
        self.assertIn('巉 and the related 嶃', commentary)

    def test_fan_keeps_the_three_water_readings_and_exact_spellings(self):
        body, commentary = self.entry('36-27').split(r'\par ', 1)
        cart, water = body.split(r'\item {\Large{氾}}', 1)
        self.assertIn(r'\item {\Large{𨊠}}', cart)
        self.assertIn('\n範\n', cart)
        self.assertNotIn('\n範\n', water)
        readings = water.split('\n笵\n', 1)[0]
        self.assertIn(r"\textit{biəm} ‘a state name", readings)
        self.assertIn(r"\textit{phiəmH} ‘overflow or inundate’", readings)
        self.assertIn(r"\textit{biəmH} ‘disperse’", readings)
        self.assertIn('\n䀀\n', water)
        self.assertIn('\n𧍙\n', water)
        self.assertIn('𥁔 contains 乏', commentary)

    def test_yi_preserves_the_odor_readings_and_the_ladling_branch(self):
        body = self.entry('37-05').split(r'\par ', 1)[0]
        odor = body.split('\n䭂\n', 1)[1].split('\n䱒\n', 1)[0]
        self.assertIn(r"\textit{qip} ‘of food, become musty", odor)
        self.assertIn(r"\textit{qit} ‘smell bad’", odor)
        self.assertIn(r"\textit{qiaep} ‘smell bad", odor)
        ladle = body.split(r'\item {\Large{挹}}', 1)[1]
        self.assertIn(r"\textit{qyip} ‘draw or ladle out liquid’", ladle)
        self.assertIn(r"\textit{qip} ‘draw or ladle out liquid’", ladle)
        self.assertIn('\n𦶂\n', ladle)
        self.assertNotIn('\n䓃\n', ladle)

    def test_lin_distinguishes_the_ration_granary_and_cold_readings(self):
        body = self.entry('38-19').split(r'\par ', 1)[0]
        rations, remainder = body.split('\n懍\n', 1)
        for spelling in rations.split('\n禀\n', 1):
            self.assertIn(r'\textit{limX}', spelling)
            self.assertIn(r'\textit{pimX}', spelling)
        cold = remainder.split('\n凜\n', 1)[1].split('\n癛\n', 1)[0]
        self.assertIn(r"\textit{limX} ‘cold", cold)
        self.assertIn(r"\textit{gim} ‘the appearance of cold", cold)
        granary = body.split(r'\item {\Large{㐭}}', 1)[1].split(r'\item {\Large{𤎭}}', 1)[0]
        self.assertIn(r'\item {\Large{廩}}', granary)
        self.assertIn('\n𠘡\n', granary)
        self.assertNotIn(r'\textit{pimX}', granary)

    def test_mian_keeps_the_basket_and_bamboo_strip_witnesses_distinct(self):
        body = self.entry('23-26').split(r'\par ', 1)[0]
        strips, bian = body.split(r'\item {\Large{邊}}', 1)
        self.assertIn('\n𥵨\n', strips)
        self.assertIn(r"\textit{myie} ‘split bamboo strips’", strips)
        self.assertNotIn('\n𥵨\n', bian)
        basket = bian.split(r'\item {\Large{籩}}', 1)[1]
        self.assertIn(r"\textit{pen} ‘a bamboo vessel for serving food", basket)
        self.assertIn(r"\textit{pyien} ‘a bamboo serving vessel’", basket)
        self.assertIn('\n𥸅\n', basket)
        self.assertNotIn('\n蝙\n', body)

    def test_mian_distinguishes_the_opposing_senses_of_turning(self):
        body = self.entry('23-31').split(r'\par ', 1)[0]
        facing = body.split('\n偭\n', 1)[1].split('\n緬\n', 1)[0]
        self.assertIn(r"\textit{myienX} ‘turn one's back on or go against’", facing)
        self.assertIn(r"\textit{myienH} ‘face or turn toward’", facing)
        flour = body.split('\n麵\n', 1)[1].split(r'\begin{itemize}', 1)[0]
        self.assertIn(r"\textit{menH} ‘wheat flour", flour)
        self.assertNotIn(r'\textit{myienH}', flour)
        self.assertNotIn('\n麪\n', body)

    def test_yan_keeps_the_two_dog_readings_and_excludes_jin_spellings(self):
        body = self.entry('24-16').split(r'\par ', 1)[0]
        dogs = body.split('\n狺\n', 1)[1].split('\n圁\n', 1)[0]
        self.assertIn(r"\textit{ṅin} ‘the sound of a dog’", dogs)
        self.assertIn(r"\textit{ṅiɨn} ‘of dogs, bark at one another or quarrel’", dogs)
        self.assertNotIn('\n㹞\n', body)
        self.assertIn(r"\textit{ṅienH} ‘go to meet or welcome’", body)

    def test_yan_separates_condolences_from_the_later_smile_reading(self):
        body = self.entry('24-19').split(r'\par ', 1)[0]
        condolence = body.split('\n喭\n', 1)[1].split('\n楌\n', 1)[0]
        self.assertIn(r'\textit{ṅanH} ‘offer condolences', condolence)
        self.assertIn(r'\textit{ṅienH} ‘offer condolences', condolence)
        self.assertIn(r'\textit{ṅeanX} ‘give a slight smile’', condolence)
        face = body.split(r'\item {\Large{顏}}', 1)[1]
        self.assertIn('\n𩕝\n', face)
        self.assertIn('\n𩠪\n', face)
        self.assertNotIn('\n甗\n', body)

    def test_chan_keeps_the_place_reading_and_exact_sun_spelling(self):
        body = self.entry('24-43').split(r'\par ', 1)[0]
        head = body.split('\n潺\n', 1)[0]
        self.assertIn(r'\textit{dẓaenX} ‘in 孱陵', head)
        completion = body.split('\n𠊩\n', 1)[1]
        self.assertIn(r'\textit{dẓaenX} ‘make manifest or prepare’', completion)
        self.assertIn(r'\textit{dẓiwenH} ‘prepare, the Shuowen spelling with 孨’', completion)
        self.assertNotIn('\n輚\n', body)

    def test_shan_keeps_the_two_fish_readings_and_the_exact_immortal_spellings(self):
        body = self.entry('24-45').split(r'\par ', 1)[0]
        fish = body.split('\n汕\n', 1)[1].split('\n訕\n', 1)[0]
        self.assertIn(r'\textit{ṣeanX} ‘of fish, rise', fish)
        self.assertIn(r'\textit{ṣaenH} ‘of fish, swim', fish)
        rising = body.split('\n仚\n', 1)[1].split('\n秈\n', 1)[0]
        self.assertIn(r'\textit{hien} ‘rise lightly', rising)
        self.assertNotIn(r'\textit{sien}', rising)
        self.assertIn('\n僊\n', body.split(r'\item {\Large{仙}}', 1)[1])

    def test_juan_keeps_the_two_dish_readings_and_the_exact_commandery_spelling(self):
        body = self.entry('25-39').split(r'\par ', 1)[0]
        dish = body.split(r'\item {\Large{臇}}', 1)[1].split(r'\item {\Large{儁}}', 1)[0]
        self.assertIn(r'\textit{tsie} ‘in 臇𦞦', dish)
        self.assertIn(r'\textit{tsiwenX} ‘a meat dish with little broth’', dish)
        self.assertIn('\n𤎱\n', dish)
        commandery = body.split('\n嶲\n', 1)[1].split(r'\begin{itemize}', 1)[0]
        self.assertIn(r'\textit{siweX} ‘in 越嶲', commandery)
        self.assertNotIn('\n鋑\n', body)

    def test_qi_distinguishes_the_silk_and_body_junction_readings(self):
        body = self.entry('26-04').split(r'\par ', 1)[0]
        silk = body.split('\n綮\n', 1)[1].split('\n晵\n', 1)[0]
        self.assertIn(r'\textit{kheyX} ‘the silk cover', silk)
        self.assertIn(r'\textit{kheṅX} ‘a juncture in the body', silk)
        self.assertIn(r'\textit{kheṅH} ‘where flesh and sinew join', silk)
        self.assertIn(r'\textit{khienH} ‘of rain, stop', body)
        self.assertNotIn('\n肈\n', body)

    def test_shi_keeps_the_moan_reading_separate_from_excrement(self):
        body = self.entry('26-20').split(r'\par ', 1)[0]
        moan = body.split('\n屎\n', 1)[1].split(r'\begin{itemize}', 1)[0]
        self.assertIn(r'\textit{xjij} ‘groan or moan, as in 殿屎’', moan)
        self.assertNotIn(r'\textit{śiyX}', moan)
        excrement = self.entry('26-19').split('\n屎\t', 1)[1].split('\n矧\t', 1)[0]
        self.assertIn(r'\textit{śiyX}', excrement)
        self.assertNotIn(r'\textit{xjij}', excrement)

    def test_xi_keeps_the_departing_sweeping_reading_apart_from_the_inherited_rising(self):
        body = self.entry('26-31').split(r'\par ', 1)[0]
        water = body.split('\n洒\n', 1)[1].split('\n哂\n', 1)[0]
        self.assertIn(r'\textit{seyX} ‘wash or cleanse', water)
        self.assertIn(r'\textit{ṣeayX} ‘sprinkle, the rising reading', water)
        self.assertIn(r'\textit{ṣeaH} ‘sprinkle and sweep’', water)
        self.assertIn('\n𠧪\n', body)
        self.assertIn('\n𠧧\n', body)

    def test_mei_keeps_both_county_readings_and_both_exact_bamboo_spellings(self):
        body = self.entry('27-14').split(r'\par ', 1)[0]
        county = body.split('\n郿\n', 1)[1].split('\n嵋\n', 1)[0]
        self.assertIn(r'\textit{miy} ‘a county', county)
        self.assertIn(r'\textit{miyH} ‘a county', county)
        self.assertIn('\n篃\n', body)
        charm = body.split(r'\item {\Large{媚}}', 1)[1]
        self.assertIn('\n䉋\n', charm)
        self.assertNotIn('\n𤃱\n', body)

    def test_wei_keeps_the_rising_and_departing_porridge_spellings_distinct(self):
        body = self.entry('27-17').split(r'\par ', 1)[0]
        self.assertRegex(body, r'(?s)䅏.{0,100}\\textit\{miɨyX\} ‘thick porridge')
        self.assertRegex(body, r'(?s)䊊.{0,100}\\textit\{miɨyH\} ‘thick porridge')
        self.assertRegex(body, r'(?s)𥹹\n.{0,100}\\textit\{miɨyH\} ‘thick porridge')
        self.assertRegex(body, r'(?s)𤈦\n.{0,100}\\textit\{hiwɨyX\} ‘fire')
        self.assertNotIn('\n𤁵\n', body)

    def test_huai_keeps_the_old_graphs_with_their_exact_departing_readings(self):
        body = self.entry('28-06').split(r'\par ', 1)[0]
        self.assertRegex(body, r'(?s)𡎯\n.{0,100}\\textit\{hweayH\} ‘collapse')
        self.assertRegex(body, r'(?s)𣀤\n.{0,100}\\textit\{kweayH\} ‘damage')
        self.assertIn(r'\textit{hwəyX} ‘break, the inherited rising reading', body)
        salt = body.split('\n𪊉\n', 1)[1]
        self.assertIn(r'\textit{qweay} ‘salt, a spelling of 䴜', salt)
        self.assertNotIn('\n䴜\n', body)

    def test_dui_distinguishes_the_traced_graphs_and_their_readings(self):
        body = self.entry('28-12').split(r'\par ', 1)[0]
        pursuit = body.split(r'\item {\Large{追}}', 1)[1].split('\n䨨\n', 1)[0]
        self.assertIn(r'\textit{ṭwiy} ‘pursue or follow', pursuit)
        self.assertIn(r'\textit{twəy} ‘carve or work jade', pursuit)
        hammer = body.split('\n鎚\n', 1)[1].split('\n磓\n', 1)[0]
        self.assertIn(r'\textit{ḍwiyH} ‘partially refined copper', hammer)
        self.assertRegex(body, r'(?s)㾽\n.{0,100}\\textit\{ḍiweH\} ‘a spelling of the illness 膇')
        self.assertNotIn('\n椎\n', body)

    def test_si_keeps_the_ancient_numeral_and_the_two_exact_breath_graph_readings(self):
        body = self.entry('29-34').split(r'\par ', 1)[0]
        self.assertRegex(body, r'(?s)𦉭\n.{0,100}\\textit\{siyH\} ‘four')
        breath = body.split('\n呬\n', 1)[1]
        self.assertIn(r'\textit{xiyH} ‘breathe or rest', breath)
        self.assertIn(r'\textit{ṭhiyH} ‘know covertly', breath)
        self.assertNotIn(r'\textit{ṭhiy}', breath)
        self.assertNotIn('\n肆\n', body)

    def test_ai_keeps_the_received_breath_and_later_dimness_cuts_separate(self):
        body = self.entry('30-06').split(r'\par ', 1)[0]
        old = body.split('\n𢟪\n', 1)[1].split('\n𢙴\n', 1)[0]
        self.assertIn(r'\textit{qəyH} ‘kindness', old)
        self.assertIn(r'\textit{xiɨyH} ‘breathe or sigh', old)
        dim = body.split('\n曖\n', 1)[1].split('\n僾\n', 1)[0]
        self.assertIn(r'\textit{qayH} ‘dim, a later pronunciation', dim)
        self.assertNotIn('\n靄\n', body)

    def test_zhi_keeps_the_four_exact_readings_of_the_anger_and_stopping_graph(self):
        body = self.entry('30-10').split(r'\par ', 1)[0]
        anger = body.split('\n懫\n', 1)[1].split('\n礩\n', 1)[0]
        for reading in ('cit', 'ṭiyH'):
            self.assertIn(rf'\textit{{{reading}}} ‘stop or block', anger)
        for reading in ('ṭhiyH', 'ciyH'):
            self.assertIn(rf'\textit{{{reading}}} ‘be spiteful or angry', anger)
        self.assertNotIn('\n懥\n', body)

    def test_shuai_keeps_the_four_head_readings_and_excludes_the_shuai_variants(self):
        body = self.entry('31-23').split(r'\par ', 1)[0]
        head = body.split('\n䢦\n', 1)[0]
        self.assertIn(r'\textit{ṣwit} ‘follow, lead', head)
        self.assertIn(r'\textit{ṣwiyH} ‘a net for birds', head)
        self.assertIn(r'\textit{lwit} ‘a norm or standard', head)
        self.assertIn(r'\textit{lwiyH} ‘a norm or standard', head)
        self.assertIn('\n𦆽\n', body)
        self.assertNotIn('\n𧍓\n', body)
        self.assertNotIn('\n𦝭\n', body)

    def test_chen_keeps_both_readings_of_chen_and_keeps_zhen_departing(self):
        body = self.entry('32-18').split(r'\par ', 1)[0]
        old = body.split('\n敶\n', 1)[1].split('\n陣\n', 1)[0]
        self.assertIn(r'\textit{ḍin} ‘an old spelling of 陳', old)
        self.assertIn(r'\textit{ḍinH} ‘draw up in ranks', old)
        array = body.split('\n陣\n', 1)[1].split('\n𨸬\n', 1)[0]
        self.assertIn(r'\textit{ḍinH} ‘a battle formation', array)
        self.assertNotIn(r'\textit{ḍin}', array)
        self.assertNotIn('\n塵\n', body)

    def test_tian_keeps_the_hunt_and_domain_distinct_from_the_vehicle_reading(self):
        body = self.entry('32-19').split(r'\par ', 1)[0]
        hunt = body.split('\n畋\n', 1)[1].split('\n甸\n', 1)[0]
        self.assertIn(r'\textit{den} ‘hunt or take game', hunt)
        self.assertIn(r'\textit{denH} ‘level or even', hunt)
        domain = body.split('\n甸\n', 1)[1]
        self.assertIn(r'\textit{denH} ‘outlying land', domain)
        self.assertIn(r'\textit{jiṅH} ‘a chariot, read as 乘', domain)
        self.assertNotIn('\n乘\n', body)

    def test_yin_keeps_the_three_meat_graph_glosses_apart(self):
        body = self.entry('32-20').split(r'\par ', 1)[0]
        meat = body.split('\n䏖\n', 1)[1].split('\n䀕\n', 1)[0]
        self.assertIn(r'\textit{ḍinX} ‘a swollen welt', meat)
        self.assertIn(r'\textit{yinX} ‘meat along the spine', meat)
        self.assertIn(r'\textit{yinH} ‘a meat term, written 春肉', meat)
        worm = body.split('\n蚓\n', 1)[1].split('\n紖\n', 1)[0]
        self.assertIn(r'\textit{yinH} ‘earthworm, the additional cut cited', worm)
        self.assertNotIn('\n螾\n', body)

    def test_shun_distinguishes_the_plants_and_keeps_chuan_in_the_rising_tone(self):
        body = self.entry('32-24').split(r'\par ', 1)[0]
        creeping = body.split('\n䑞\n', 1)[1].split('\n𡐩\n', 1)[0]
        hibiscus = body.split('\n蕣\n', 1)[1].split('\n𧂌\n', 1)[0]
        self.assertIn(r'\textit{śiwinH} ‘a trailing plant', creeping)
        self.assertIn(r'\textit{śiwinH} ‘rose of Sharon', hibiscus)
        self.assertIn(r'\textit{chiwinX} ‘turn back to back', body.split('\n僢\n', 1)[1])
        self.assertNotIn('\n眴\n', body)
        self.assertNotIn('\n䀢\n', body)

    def test_jin_separates_the_two_rising_rhymes_and_the_jin_graphs(self):
        body = self.entry('32-29').split(r'\par ', 1)[0]
        tree, halberd = body.split('\n榗\n', 1)[1].split('\n戩\n', 1)
        self.assertIn(r'\textit{tsienH} ‘the name of a tree', tree)
        self.assertIn(r'\textit{tsienX} ‘blessing or good fortune', halberd)
        self.assertIn(r'\textit{tsinX} ‘bring to an end', halberd)
        self.assertIn(r'\textsuperscript{·hallebard}', halberd)
        self.assertNotIn('\n璡\n', body)
        self.assertNotIn('\n䗯\n', body)

    def test_xun_keeps_angling_apart_from_flight_and_preserves_the_three_sprinkling_cuts(self):
        body = self.entry('32-35').split(r'\par ', 1)[0]
        head = body.split('\n迅\n', 1)[0]
        sprinkling = body.split('\n汛\n', 1)[1].split('\n扟\n', 1)[0]
        self.assertIn(r'\textit{sinH} ‘fly so fast', head)
        self.assertIn(r'\textit{ṭiweyH} ‘angle for fish', head)
        for reading in ('sinH', 'ṣeayH', 'senH'):
            self.assertIn(rf'\textit{{{reading}}}', sprinkling)
        self.assertNotIn('\n奞\n', body)
        self.assertNotIn('\n𢏤\n', body)

    def test_xin_keeps_the_level_reading_off_the_two_archaic_sincerity_spellings(self):
        body = self.entry('32-36').split(r'\par ', 1)[0]
        head, variants = body.split('\n㐰\n', 1)
        mouth, heart = variants.split('\n訫\n', 1)
        self.assertIn(r'\textit{śin} ‘extend or straighten', head)
        self.assertIn(r'\textit{sinH} ‘sincere', mouth)
        self.assertIn(r'\textit{sinH} ‘sincere', heart)
        self.assertNotIn(r'\textit{śin}', variants)

    def test_shen_does_not_import_co_rhyming_graphs_into_doubled_sheng(self):
        body = self.entry('32-37').split(r'\par ', 1)[0]
        self.assertIn(r'\textit{ṣin} ‘numerous or standing together', body)
        for graph in ('莘', '詵', '燊'):
            self.assertNotIn(f'\n{graph}\n', body)

    def test_tun_keeps_the_two_dian_branches_and_their_readings_distinct(self):
        body = self.entry('33-12').split(r'\par ', 1)[0]
        head, branches = body.split(r'\item {\Large{𣪍}}', 1)
        striking, palace = branches.split(r'\item {\Large{殿}}', 1)
        self.assertIn(r'\textit{denH} ‘the thigh', head)
        self.assertIn('\n𩪔\n', striking)
        self.assertIn(r'\textit{denH} ‘a hall or palace', palace)
        self.assertIn(r'\textit{tenH} ‘bring up the rear', palace)
        self.assertIn('\n臀\n', palace)

    def test_yin_earthen_branch_keeps_the_cicada_and_water_readings_with_their_exact_graphs(self):
        body = self.entry('33-19').split(r'\par ', 1)[0]
        worm = body.split('\n螾\n', 1)[1].split('\n演\n', 1)[0]
        self.assertIn(r'\textit{yin} ‘a cold-season cicada', worm)
        self.assertIn(r'\textit{yinX} ‘an earthworm', worm)
        self.assertIn(r'\textit{yinH} ‘an additional cut cited', worm)
        branch = body.split(r'\item {\Large{夤}}', 1)[1]
        self.assertIn('\n濥\n', branch)
        self.assertNotIn('\n𧍢\n', body)

    def test_cun_distinguishes_the_comparative_grass_reading_from_the_exact_tree_head(self):
        body = self.entry('33-22').split(r'\par ', 1)[0]
        grass, remainder = body.split('\n荐\n', 1)[1].split('\n栫\n', 1)
        tree = remainder.split('\n洊\n', 1)[0]
        self.assertIn(r'\textit{dzwənH} ‘grass, the rounded reading transmitted', grass)
        self.assertIn(r'\textit{dzenH} ‘enclose', tree)
        self.assertIn(r'\textit{dzwənH} ‘a kind of tree', tree)
        self.assertNotIn('\n薦\n', body)
        self.assertNotIn('\n瀳\n', body)

    def test_ben_distinguishes_the_departing_head_from_the_cattle_graph(self):
        body = self.entry('33-28').split(r'\par ', 1)[0]
        head = body.split('\n𢍃\n', 1)[0]
        cattle = body.split('\n犇\n', 1)[1].split('\n逩\n', 1)[0]
        self.assertIn(r'\textit{pwənH} ‘rush or make for a place', head)
        self.assertIn(r'\textit{pwən} ‘cattle taking fright', cattle)
        self.assertNotIn(r'\textit{pwənH}', cattle)
        self.assertIn('\n𪔵\n', body)
        self.assertNotIn('\n饙\n', body)

    def test_chuan_does_not_transfer_canal_readings_between_furrow_graphs(self):
        body = self.entry('34-06').split(r'\par ', 1)[0]
        head, furrows = body.split('\n𤰕\n', 1)
        double_stream, single_stream = furrows.split('\n甽\n', 1)
        self.assertIn(r'\textit{khwən} ‘earth', head)
        self.assertIn(r'\textit{chiwen} ‘a river', head)
        self.assertIn(r'\textit{kwenX}', double_stream)
        for reading in ('zwin', 'ciwinH'):
            self.assertNotIn(rf'\textit{{{reading}}}', double_stream)
            self.assertIn(rf'\textit{{{reading}}}', single_stream)

    def test_sun_keeps_the_departing_head_and_the_level_grass_under_xun(self):
        body = self.entry('34-28').split(r'\par ', 1)[0]
        head = body.split('\n蓀\n', 1)[0]
        branch = body.split(r'\item {\Large{遜}}', 1)[1]
        self.assertIn(r'\textit{swən} ‘grandchild', head)
        self.assertIn(r'\textit{swənH} ‘yield', head)
        parent, herb = branch.split('\n䕖\n', 1)
        self.assertIn(r'\textit{swənH} ‘flee', parent)
        self.assertIn(r'\textit{swən} ‘an aromatic herb', herb)
        self.assertNotIn('\n潠\n', body)

    def test_jie_distinguishes_the_rising_zan_and_nests_the_sow_under_the_fan(self):
        body = self.entry('35-16').split(r'\par ', 1)[0]
        zan = body.split('\n寁\n', 1)[1].split('\n睫\n', 1)[0]
        fan = body.split(r'\item {\Large{箑}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn(r'\textit{dziep} ‘quick', zan)
        self.assertIn(r'\textit{tsəmX} ‘quick', zan)
        self.assertIn('\n𧲌\n', fan)
        self.assertIn(r'\textit{ṣaep} ‘a sow', fan)
        self.assertNotIn('\n䀹\n', body)

    def test_fa_keeps_the_three_fan_readings_and_both_coffin_cuts(self):
        body = self.entry('35-20').split(r'\par ', 1)[0]
        water = body.split('\n泛\n', 1)[1].split('\n窆\n', 1)[0]
        burial = body.split('\n窆\n', 1)[1].split('\n貶\n', 1)[0]
        self.assertIn(r'\textit{phiəmH} ‘overflow', water)
        self.assertIn(r'\textit{biəp} ‘the sound of water', water)
        self.assertIn(r'\textit{piəwṅX} ‘overturn, a cited spelling', water)
        self.assertIn(r'\textit{piemH} ‘lower the coffin', burial)
        self.assertIn(r'\textit{pəṅH} ‘lower the coffin', burial)
        self.assertIn('\n𪀐\n', body)
        self.assertNotIn('\n𩾳\n', body)

    def test_yan_keeps_the_two_covering_cuts_and_the_inherited_dark_reading(self):
        body = self.entry('36-09').split(r'\par ', 1)[0]
        head = body.split('\n𢍔\n', 1)[0]
        hand = body.split('\n揜\n', 1)[1].split('\n渰\n', 1)[0]
        dark = body.split('\n黭\n', 1)[1].split('\n媕\n', 1)[0]
        self.assertIn(r'\textit{kəm} ‘agree', head)
        self.assertIn(r'\textit{qiemX} ‘cover', head)
        self.assertIn(r'\textit{qamX} ‘cover something with the hand', hand)
        self.assertIn(r'\textit{qəmX} ‘dark', dark)
        self.assertIn(r'\textit{qamX} ‘dark', dark)
        self.assertNotIn('\n掩\n', body)

    def test_han_keeps_the_exact_place_name_on_han_and_the_rising_boat_reading(self):
        body = self.entry('38-02').split(r'\par ', 1)[0]
        square, curved = body.split(r'\item {\Large{函}}', 1)
        head = square.split('\n𩔞\n', 1)[0]
        river = curved.split('\n涵\n', 1)[1].split('\n菡\n', 1)[0]
        self.assertIn(r'\textit{heam} ‘contain, the inherited comparative reading', head)
        self.assertIn(r'\textit{heam} ‘in 函谷 Pass', curved)
        self.assertNotIn('函谷 Pass', head)
        self.assertIn(r'\textit{həmX} ‘of water entering a boat', river)
        self.assertIn('\n𩄙\n', square)
        self.assertIn('\n䨡\n', curved)

    def test_shen_keeps_the_annotated_flue_heads_and_the_two_deep_derivatives(self):
        body = self.entry('38-26').split(r'\par ', 1)[0]
        _, flues = body.split('\n𥥿\n', 1)
        first, second = flues.split('\n𥥦\n', 1)
        deep = body.split(r'\item {\Large{深}}', 1)[1]
        self.assertIn(r'\textit{ṣim} ‘a stove flue', first)
        self.assertIn(r'\textit{dəmX} ‘a stove flue', second)
        self.assertNotIn(r'\textit{dəmX}', first)
        self.assertIn('\n𦸂\n', deep)
        self.assertIn('\n𢊖\n', deep)

    def test_bian_keeps_the_rising_tree_reading_and_both_litter_cuts(self):
        body = self.entry('23-25').split(r'\par ', 1)[0]
        tree = body.split('\n楩\n', 1)[1].split('\n鞭\n', 1)[0]
        litter = body.split('\n箯\n', 1)[1].split('\n鯾\n', 1)[0]
        self.assertIn(r'\textit{byienX} ‘a kind of tree’', tree)
        self.assertIn(r'\textit{bienH} ‘a kind of tree, the inherited departing reading', tree)
        self.assertIn(r'\textit{byien} ‘a bamboo litter', litter)
        self.assertIn(r'\textit{pyien} ‘a bamboo litter', litter)
        self.assertNotIn('\n鯿\n', body)

    def test_mian_keeps_both_rising_cuts_without_the_annotated_departing_cut(self):
        body = self.entry('23-32').split(r'\par ', 1)[0]
        head, derivatives = body.split('\n眄\n', 1)
        eye = derivatives.split('\n沔\n', 1)[0]
        self.assertIn(r'\textit{menX} ‘be hidden from sight’', head)
        self.assertIn(r'\textit{myienX} ‘be hidden from sight’', head)
        self.assertNotIn(r'\textit{menH}', head)
        self.assertIn(r'\textit{menH} ‘look askance’', eye)
        self.assertIn('\n麪\n', derivatives)
        self.assertNotIn('\n麵\n', derivatives)

    def test_guan_restores_the_independently_numbered_cap_and_capping(self):
        body = self.entry('25-04').split(r'\par ', 1)[0]
        self.assertIn(r'\huge{冠}', body)
        self.assertIn(r'\textit{kwan} ‘headdress', body)
        self.assertIn(r'\textit{kwanH} ‘put on a cap', body)

    def test_k167_notes_printed_tables_without_displacing_canonical_graphs(self):
        body = self.entry('23-12')
        self.assertIn(r'\huge{奐}', body)
        self.assertIn(r'\item {\Large{敻}}', body)
        self.assertIn('渙\t', body)
        self.assertIn('瓊\t', body)
        self.assertNotIn(r'\gsctarget{25-13}', self.book)
        self.assertIn(r'\gsclink{20-09}', body)

    def test_kan_restores_kan_as_head_and_keeps_the_two_gruel_graphs_apart(self):
        body = self.entry('24-03').split(r'\par ', 1)[0]
        head, derivatives = body.split('\n偘\n', 1)
        self.assertIn(r'\huge{侃}', head)
        self.assertIn(r'\textit{khanX}', head)
        self.assertIn(r'\textit{khanH}', head)
        self.assertIn('\n𩱡\n', derivatives)
        self.assertIn(r'\textit{kjon} ‘gruel', derivatives)
        self.assertNotIn('\n𩱤\n', derivatives)

    def test_han_keeps_the_three_fire_graph_cuts_without_importing_the_nan_branch(self):
        body = self.entry('24-10').split(r'\par ', 1)[0]
        fire = body.split('\n熯\n', 1)[1].split('\n漢\n', 1)[0]
        self.assertIn(r'\textit{hanX} ‘dry in the sun', fire)
        self.assertIn(r'\textit{hanH} ‘dry by fire’', fire)
        self.assertIn(r'\textit{ñienX} ‘look parched', fire)
        self.assertIn('\n㵄\n', body)
        self.assertNotIn('\n灘\n', body)
        self.assertNotIn('\n𤅩\n', body)

    def test_yan_distinguishes_the_cliff_goose_and_fire_cuts(self):
        body = self.entry('24-15').split(r'\par ', 1)[0]
        head, derivatives = body.split('\n鳫\n', 1)
        self.assertIn(r'\textit{hanX} ‘a rocky cliff', head)
        self.assertIn(r'\textit{hanH} ‘a rocky cliff', head)
        goose = derivatives.split('\n㷳\n', 1)[0]
        fire = derivatives.split('\n㷳\n', 1)[1]
        self.assertIn(r'\item {\Large{鴈}}', goose)
        self.assertIn(r'\item {\Large{雁}}', goose)
        self.assertIn(r'\textit{ṅanH} ‘the color of fire’', fire)
        self.assertNotIn(r'\textit{ṅaenH}', fire)

    def test_shan_keeps_the_prefecture_separate_from_departing_shanshan(self):
        body = self.entry('24-25').split(r'\par ', 1)[0]
        place = body.split('\n鄯\n', 1)[1].split('\n僐\n', 1)[0]
        self.assertIn(r'\textit{jienX} ‘Shan Prefecture', place)
        self.assertIn(r'\textit{jienH} ‘in Shanshan', place)
        self.assertIn(r'\textit{cienX} ‘the opening of the ear’', body)
        self.assertIn('\n譱\n', body)
        self.assertNotIn('\n𢵈\n', body)

    def test_zhan_keeps_the_mill_word_and_the_level_spelling_of_chan(self):
        body = self.entry('24-26').split(r'\par ', 1)[0]
        mill = body.split('\n輾\n', 1)[1].split('\n碾\n', 1)[0]
        tread = body.split('\n蹍\n', 1)[1].split('\n㜊\n', 1)[0]
        self.assertIn(r'\textit{ṭienX} ‘turn over', mill)
        self.assertIn(r'\textit{ṇienH} ‘a water-powered mill’', mill)
        self.assertIn(r'\textit{ṇienX} ‘trample', tread)
        self.assertIn(r'\textit{ṭienX} ‘tread or trample’', tread)
        self.assertIn(r'\textit{ḍien} ‘tread or follow a course', tread)

    def test_chan_separates_winding_cuts_and_uses_the_chan_fish_graph(self):
        body = self.entry('24-28').split(r'\par ', 1)[0]
        winding = body.split('\n纏\n', 1)[1].split('\n瀍\n', 1)[0]
        self.assertIn(r'\textit{ḍien} ‘wind or entwine', winding)
        self.assertIn(r'\textit{ḍienH} ‘wind something around an object’', winding)
        self.assertIn('\n𩼼\n', body)
        self.assertNotIn('\n鱣\n', body)
        self.assertNotIn('\n緾\n', body)

    def test_yan_separates_the_narrow_rhyme_and_gruel_attestations(self):
        body = self.entry('24-29').split(r'\par ', 1)[0]
        narrow = body.split('\n𢯼\n', 1)[1].split(r'\begin{itemize}', 1)[0]
        grain = body.split(r'\item {\Large{餰}}', 1)[1]
        inherited, rotated = grain.split('\n𩜾\n', 1)
        self.assertIn(r'\textit{yinX}', narrow)
        self.assertIn(r'\textit{yinH}', narrow)
        self.assertIn(r'\textit{khien} ‘gruel, the inherited transcription’', inherited)
        self.assertIn(r'\textit{cien} ‘thick gruel', inherited)
        self.assertIn(r'\textit{kjon} ‘gruel’', rotated)
        self.assertNotIn(r'\textit{khien}', rotated)

    def test_shan_preserves_both_cuts_and_the_rare_departing_graphs(self):
        body = self.entry('24-38').split(r'\par ', 1)[0]
        head, derivatives = body.split('\n傓\n', 1)
        fire = derivatives.split('\n煽\n', 1)[1].split('\n𧎥\n', 1)[0]
        self.assertIn(r'\textit{śien} ‘fan to cool’', head)
        self.assertIn(r'\textit{śienH} ‘a door leaf or a fan', head)
        self.assertIn(r'\textit{śien} ‘of a fire', fire)
        self.assertIn(r'\textit{śienH} ‘look fiercely ablaze’', fire)
        for graph in ('𧎥', '𦶋', '𥰢'):
            self.assertIn(f'\n{graph}\n', derivatives)

    def test_can_separates_piercing_eating_and_rounded_mourning_food(self):
        body = self.entry('24-40').split(r'\par ', 1)[0]
        self.assertIn(r'\textit{dzan} ‘pierce or bore through’', body.split('\n餐\n', 1)[0])
        self.assertIn(r'\textit{tshan} ‘eat or swallow', body.split('\n餐\n', 1)[1])
        mourning = body.split('\n殩\n', 1)[1].split(r'\item', 1)[0]
        self.assertIn(r'\textit{tshwanH} ‘in 殩孝', mourning)
        self.assertNotIn('\n湌\n', body)
        self.assertNotIn('\n飡\n', body)

    def test_qian_does_not_transfer_both_dancing_cuts_to_jian(self):
        body = self.entry('24-42').split(r'\par ', 1)[0]
        short = body.split('\n蹮\n', 1)[1].split('\n𨝍\n', 1)[0]
        long = body.split('\n躚\n', 1)[1].split('\n櫏\n', 1)[0]
        self.assertIn(r'\textit{sen}', short)
        self.assertNotIn(r'\textit{sien}', short)
        self.assertIn(r'\textit{sen}', long)
        self.assertIn(r'\textit{sien}', long)
        self.assertIn('\n𨙙\n', body)
        self.assertNotIn('\n仙\n', body)

    def test_san_preserves_both_bamboo_cuts_and_distinguishes_sleet_from_dwelling(self):
        body = self.entry('24-44').split(r'\par ', 1)[0]
        bamboo = body.split('\n䉈\n', 1)[1].split('\n𢄻\n', 1)[0]
        sleet = body.split('\n霰\n', 1)[1].split('\n饊\n', 1)[0]
        dwelling = body.split('\n𢊰\n', 1)[1]
        self.assertIn(r'\textit{sanX} ‘the peach-branch bamboo', bamboo)
        self.assertIn(r'\textit{sat} ‘the peach-branch bamboo', bamboo)
        self.assertIn(r'\textit{senH} ‘sleet', sleet)
        self.assertIn(r'\textit{senH} ‘a dwelling’', dwelling)

    def test_fan_separates_the_textual_harness_reading_from_the_fence(self):
        body = self.entry('24-50')
        hedge = body.split(r'\item {\Large{樊}}', 1)[1].split('\n蠜\n', 1)[0]
        self.assertIn(r'\textit{biən} ‘a cage or fence', hedge)
        self.assertIn(r"\textit{ban} ‘a horse's girth or harness strap", hedge)
        self.assertIn(r'\textit{biun} ‘ugly in appearance’', body)
        self.assertIn('薄官 head for the analogous harness word is 繁, not 樊', body)
        self.assertNotIn('\n䋣\n', body)

    def test_fan_keeps_three_distinct_guangyun_readings_and_the_older_ornament(self):
        body = self.entry('24-52').split(r'\par ', 1)[0]
        ornament, abundance = body.split(r'\item {\Large{繁}}', 1)
        abundance = abundance.split('\n蘩\n', 1)[0]
        self.assertIn(r'\textit{biənH} ‘the inherited departing transcription', ornament)
        self.assertIn('\n𦅳\n', ornament)
        self.assertIn(r'\textit{biən} ‘dense, numerous or abundant’', abundance)
        self.assertIn(r'\textit{ban} ‘a horse ornament or harness strap', abundance)
        self.assertIn(r'\textit{ba} ‘a surname’', abundance)

    def test_duan_does_not_transfer_the_departing_reading_to_the_heel_patch(self):
        body = self.entry('25-23').split(r'\par ', 1)[0]
        head, derivatives = body.split('\n鍛\n', 1)
        patch = derivatives.split('\n緞\n', 1)[1]
        self.assertIn(r'\textit{dwanH} ‘a division or section', head)
        self.assertIn(r'\textit{twanH} ‘strike or hammer', head)
        self.assertIn(r'\textit{thwanH} ‘the inherited aspirated transcription', head)
        self.assertIn(r'\textit{dwanX} ‘a shoe heel patch', patch)
        self.assertNotIn(r'\textit{dwanH}', patch)

    def test_shi_separates_the_deity_spelling_from_the_two_departing_witnesses(self):
        body = self.entry('26-07')
        head = body.split('\n𥘅\n', 1)[0]
        eye = body.split('\n眎\n', 1)[1].split('\n祁\n', 1)[0]
        self.assertIn(r'\textit{jiyH} ‘show or set before someone’', head)
        self.assertIn(r'\textit{gyie} ‘an earth deity', head)
        self.assertIn(r'\textit{jiyH} ‘look or see; at 神至, show or present’', eye)
        self.assertIn('常利 for looking and 神至 for presenting', body)
        self.assertNotIn('\n眡\n', body)
        self.assertNotIn('\n眂\n', body)

    def test_ji_keeps_the_rice_derivative_and_excludes_the_qi_graphs(self):
        body = self.entry('27-03')
        head = body.split('\n兾\n', 1)[0]
        rice = body.split('\n䆊\n', 1)[1]
        self.assertIn(r'\textit{kiyH} ‘Ji, an ancient region or place name', head)
        self.assertIn(r'\textit{dzwiyH} ‘sticky rice plants’', rice)
        self.assertNotIn('\n穊\n', body)
        self.assertNotIn('\n覬\n', body)
        self.assertNotIn('\n𩥉\n', body)

    def test_xue_separates_exact_swift_flight_from_the_later_bird_name(self):
        body = self.entry('29-06')
        bird = body.split('\n鴥\n', 1)[1].split('\n鴪\n', 1)[0]
        exact = body.split('\n鴪\n', 1)[1].split(r'\par', 1)[0]
        self.assertIn(r'\textit{yiwit} ‘fly swiftly, of a bird’', bird)
        self.assertIn(r'\textit{ḫwet} ‘a bird name’', bird)
        self.assertIn(r'\textit{yiwit} ‘fly swiftly’', exact)
        self.assertNotIn(r'\textit{ḫwet}', exact)
        self.assertNotIn('\n䆷\n', body)
        self.assertNotIn('\n䆝\n', body)

    def test_xue_keeps_the_rubbing_reading_and_the_exact_piercing_graph(self):
        body = self.entry('29-07')
        sign = body.split('\n卹\n', 1)[1].split('\n䘏\n', 1)[0]
        self.assertIn(r'\textit{swit} ‘worry or take pity', sign)
        self.assertIn(r'\textit{swət} ‘scratch or rub', sign)
        self.assertIn('\n䆝\n', body)
        self.assertNotIn('\n䆷\n', body)
        self.assertNotIn('\n洫\n', body)

    def test_zhi_keeps_the_two_later_ti_readings_and_labels_inherited_aspiration(self):
        body = self.entry('29-16')
        anger = body.split('\n懥\n', 1)[1].split('\n嚏\n', 1)[0]
        later = body.split('\n嚔\n', 1)[1].split('\n𢷟\n', 1)[0]
        self.assertIn(r'\textit{ṭhiyH} ‘be angry, the inherited aspirated transcription’', anger)
        self.assertIn(r'\textit{ḍiyH} ‘be angry or resentful’', anger)
        self.assertIn(r'\textit{teyH} ‘sneeze, another spelling of 嚏’', later)
        self.assertIn(r'\textit{ṭiyH} ‘be obstructed, a spelling of 疐’', later)
        self.assertNotIn('\n啑\n', body)

    def test_li_distinguishes_the_chestnut_graphs_from_other_phonetics(self):
        body = self.entry('29-23')
        fear = body.split('\n慄\n', 1)[1].split('\n溧\n', 1)[0]
        chill = body.split('\n凓\n', 1)[1].split('\n篥\n', 1)[0]
        self.assertIn(r'\textit{lit} ‘fear or tremble’', fear)
        self.assertIn(r'\textit{lit} ‘chill wind', chill)
        self.assertIn('\n𣡷\n', body)
        self.assertNotIn('\n䬆\n', body)
        self.assertNotIn('\n栵\n', body)

    def test_li_distinguishes_the_tear_reading_and_the_two_wrench_graph_senses(self):
        body = self.entry('29-25')
        tear = body.split('\n淚\n', 1)[1].split('\n唳\n', 1)[0]
        wrench = body.split('\n捩\n', 1)[1].split('\n綟\n', 1)[0]
        self.assertIn(r'\textit{lwiyH} ‘tears’', tear)
        self.assertIn(r'\textit{leyH} ‘a plectrum for the pipa’', wrench)
        self.assertIn(r'\textit{let} ‘twist or wrench', wrench)
        self.assertNotIn('\n盭\n', body)

    def test_ji_keeps_two_jealousy_readings_and_the_plant_creature_distinction(self):
        body = self.entry('29-29')
        jealousy = body.split('\n嫉\n', 1)[1].split('\n蒺\n', 1)[0]
        plant = body.split('\n蒺\n', 1)[1].split('\n㑵\n', 1)[0]
        creature = body.split('\n𧎿\n', 1)[1].split('\n愱\n', 1)[0]
        self.assertIn(r'\textit{dzit} ‘resent another', jealousy)
        self.assertIn(r'\textit{dziyH} ‘envy or be jealous’', jealousy)
        self.assertIn('puncture vine', plant)
        self.assertIn('centipede-like creature', creature)
        self.assertNotIn('\n揤\n', body)

    def test_qi_keeps_the_two_cuts_of_qie_in_the_qie_branch(self):
        body = self.entry('29-31')
        shout = body.split('\n叱\n', 1)[1].split(r'\begin{itemize}', 1)[0]
        branch = body.split(r'\item {\Large{切}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn(r'\textit{chit} ‘shout at or rebuke', shout)
        self.assertIn(r'\textit{tshit} ‘a sharp cry', shout)
        self.assertIn(r'\textit{tshet} ‘cut, carve', branch)
        self.assertIn(r'\textit{tsheyH} ‘numerous or all', branch)
        self.assertIn('\n沏\n', branch)
        self.assertIn('\n砌\n', branch)
        self.assertNotIn('\n柒\n', body)

    def test_qi_lacquer_distinguishes_the_river_head_and_two_ornament_readings(self):
        body = self.entry('29-32')
        river = body.split('\n漆\n', 1)[1].split('\n柒\n', 1)[0]
        ornament = body.split('\n䰍\n', 1)[1].split('\n𠻟\n', 1)[0]
        self.assertIn('a river in Qi and a surname', river)
        self.assertIn(r'\textit{tshiyH} ‘coat an object with lacquer', ornament)
        self.assertIn(r'\textit{hiuw} ‘red-and-black lacquer ornament', ornament)
        self.assertNotIn('\n𦸝\n', body)

    def test_bi_distinguishes_the_normalized_head_and_the_nose_branch(self):
        body = self.entry('29-39')
        head = body.split('\n痹\n', 1)[0]
        water = body.split('\n淠\n', 1)[1].split(r'\begin{itemize}', 1)[0]
        nose = body.split(r'\item {\Large{鼻}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn('normalized graph at 𢌿', head)
        self.assertIn('\n𢌿\n', head)
        self.assertIn(r'\textit{phyieyH} ‘a river in Runan', water)
        self.assertIn(r'\textit{pheyH} ‘a river in Runan', water)
        self.assertIn(r'\textit{phyieyH} ‘the sound of rushing water', nose)
        self.assertNotIn('\n䫁\n', nose)

    def test_yi_keeps_both_boar_cuts_and_separates_the_two_spice_branches(self):
        body = self.entry('30-09')
        head = body.split('\n𧱏\n', 1)[0]
        resolve, dull = body.split(r'\item {\Large{毅}}', 1)[1].split(r'\item {\Large{顡}}', 1)
        self.assertIn(r'\textit{ṅiɨyH} ‘a pig bristling in anger’', head)
        self.assertIn(r'\textit{ṅiH} ‘a pig bristling in anger’', head)
        self.assertIn('\n藙\n', resolve)
        self.assertIn('\n𧅙\n', dull)
        self.assertNotIn(r'\textit{ṅiH}', resolve)
        self.assertIn('怪-rhyme entry', body)

    def test_dui_distinguishes_carriage_members_and_the_zengyun_reading(self):
        body = self.entry('31-14')
        carriage = body.split('\n轛\n', 1)[1].split('\n𣝉\n', 1)[0]
        resentment = body.split('\n譵\n', 1)[1].split('\n㠚\n', 1)[0]
        self.assertIn(r'\textit{ṭwiyH} ‘a transverse bar', carriage)
        self.assertIn(r'\textit{twəyH} ‘an upright member', carriage)
        self.assertIn(r'\textit{ḍwiyH} ‘resent, a spelling of 懟', resentment)
        self.assertIn(r'\textit{dwəyH} ‘resent, a later reading', resentment)
        self.assertIn('the Zengyun lists it at 徒對', body)
        self.assertNotIn('\n譈\n', body)

    def test_yu_separates_lu_and_bi_derivatives_and_keeps_lu_stone_reading(self):
        main, branches = self.entry('31-18').split(r'\item {\Large{律}}', 1)
        rule, brush = branches.split(r'\item {\Large{筆}}', 1)
        self.assertIn(r'\textit{lwət} ‘project irregularly', main.split('\n硉\n', 1)[1])
        self.assertIn('\n葎\n', rule)
        self.assertNotIn('\n潷\n', rule)
        self.assertIn(r'\textit{pit} ‘strain off the dregs’', brush.split('\n潷\n', 1)[1])
        self.assertIn('\n𨅗\n', brush)

    def test_pin_keeps_both_riverbank_readings_and_the_attested_smile_reading(self):
        body = self.entry('32-39')
        riverbank, smile = body.split('\n瀕\n', 1)[1].split('\n嚬\n', 1)
        smile = smile.split('\n顰\n', 1)[0]
        self.assertIn(r'\textit{pyin} ‘riverbank', riverbank)
        self.assertIn(r'\textit{byin} ‘riverbank', riverbank)
        self.assertIn(r'\textit{byin} ‘smile in the Guangyun; knit the brows', smile)
        self.assertNotIn(r'\textit{bin}', smile)
        self.assertNotIn('\n濱\n', body)

    def test_gun_keeps_the_robes_and_the_two_jiyun_water_spellings(self):
        body = self.entry('34-02')
        robe, seedling = body.split('\n袞\n', 1)[1].split('\n蔉\n', 1)
        plants, water = seedling.split('\n滾\n', 1)
        traditional, other = water.split('\n滚\n', 1)
        self.assertIn(r'\textit{kwənX} ‘the sovereign', robe)
        self.assertIn('\n蓘\n', plants)
        self.assertIn(r'\textit{kwənH} ‘of water', traditional)
        self.assertIn(r'\textit{kwənX} ‘of a large body of water', other)
        self.assertNotIn('\n輥\n', body)

    def test_hun_distinguishes_the_livestock_reading_and_stifling_heat(self):
        body = self.entry('34-10')
        enclosure, rest = body.split('\n慁\n', 1)
        water = rest.split('\n溷\n', 1)[1]
        self.assertIn(r'\textit{ḫwənH} ‘a privy; a pig enclosure’', enclosure)
        self.assertIn(r'\textit{ḫwaenH} ‘grain-fed domestic animals', enclosure)
        self.assertIn('\n㥵\n', rest)
        self.assertIn(r'\textit{ḫwən} ‘oppressive or stifling heat’', water)
        self.assertNotIn('\n混\n', body)

    def test_tun_keeps_the_gait_and_withdrawal_readings_on_their_own_graphs(self):
        body = self.entry('34-22')
        head, rest = body.split('\n𢄉\n', 1)
        withdrawal = rest.split('\n遯\n', 1)[1]
        self.assertIn(r'\textit{dwən} ‘a young pig’', head)
        self.assertIn(r'\textit{dwənX} ‘walk without lifting the feet', head)
        self.assertIn(r'\textit{dwənH} ‘walk with dragging feet', head)
        self.assertIn(r'\textit{dwənX} ‘withdraw or flee’', withdrawal)
        self.assertIn(r'\textit{dwənH} ‘escape, hide, or depart’', withdrawal)
        self.assertNotIn('\n遁\n', body)

    def test_cun_distinguishes_the_cutting_spellings_and_later_qian_value(self):
        body = self.entry('34-27')
        head, rest = body.split('\n忖\n', 1)
        hand, knife = rest.split('\n𢩭\n', 1)[1].split('\n刌\n', 1)
        self.assertIn(r'\textit{tshwənH} ‘a unit of length', head)
        self.assertIn(r'\textit{tshwənX} ‘cut off or sever’', hand)
        self.assertIn(r'\textit{tshienX} ‘cut apart, the separate later reading', knife)
        self.assertNotIn('\n䍎\n', body)

    def test_sun_marks_the_quail_loan_and_keeps_both_jun_glosses(self):
        body = self.entry('34-31')
        bird, measure = body.split(r'\item {\Large{準}}', 1)
        self.assertIn(r'\textit{swinX} ‘a hunting bird', bird)
        self.assertIn(r'\textit{jiwin} ‘quail', bird)
        self.assertIn('rather than an exact Guangyun cut of 隼', bird)
        self.assertIn(r'\textit{ciwinX} ‘level or make even', measure)
        self.assertIn(r'\textit{ciwet} ‘the nose or bridge of the nose', measure)
        self.assertNotIn('\n埻\n', body)

    def test_jun_separates_the_water_graphs_and_uses_the_exact_jade_cut(self):
        body = self.entry('34-32')
        water, jade = body.split(r'\item {\Large{璿}}', 1)
        self.assertIn('\n濬\n', water)
        self.assertIn('\n𣽊\n', water)
        self.assertNotIn('\n浚\n', water)
        self.assertIn(r'\textit{giwen} ‘deepen a channel', water)
        self.assertIn(r'\textit{yiweyH} ‘perspicacious', water)
        self.assertEqual(jade.count(r'\textit{ziwen}'), 3)
        self.assertNotIn(r'\textit{zwin}', jade)

    def test_zhe_keeps_the_collar_collation_apart_from_the_checked_mental_word(self):
        body = self.entry('35-09')
        collar = body.split('\n㡇\n', 1)[1].split('\n㭯\n', 1)[0]
        mind = body.split('\n㤴\n', 1)[1].split('\n㳧\n', 1)[0]
        self.assertIn(r'\textit{tem} ‘a collar', collar)
        self.assertIn(r'\textit{chiep} ‘in 偛㤴', mind)
        self.assertIn(r'\textit{ṭhiep} ‘rest or cease', mind)
        self.assertNotIn(r'\textit{tem}', mind)
        self.assertIn(r'\textit{ṇiaep} ‘fly or rise into the air', body)

    def test_cha_preserves_the_two_tool_glosses_and_four_speech_cuts(self):
        body = self.entry('35-17')
        knife = body.split('\n鍤\n', 1)[1].split('\n㛼\n', 1)[0]
        speech = body.split('\n喢\n', 1)[1].split('\n𣖄\n', 1)[0]
        self.assertIn(r'\textit{tṣheap} ‘a spade', knife)
        self.assertIn(r'\textit{ṭhiep} ‘a needle', knife)
        self.assertEqual(speech.count(r'\textit{'), 4)
        self.assertIn(r'\textit{ṭhiaep} ‘fly upward', body)
        self.assertNotIn('\n疀\n', body)
        self.assertNotIn('\n䎎\n', body)

    def test_qian_keeps_the_rising_plant_and_the_two_board_and_spade_senses(self):
        body = self.entry('36-04')
        plant, implement = body.split(r'\item {\Large{芡}}', 1)[1].split(r'\item {\Large{杴}}', 1)
        self.assertIn(r'\textit{giemX} ‘fox nut', plant)
        self.assertNotIn(r'\textit{giemH}', plant)
        self.assertIn(r'\textsuperscript{gran·}\textsuperscript{herb˸}', plant)
        alternate = implement.split('\n㸝\n', 1)[1]
        self.assertIn(r'\textit{xiaem} ‘a spade', alternate)
        self.assertIn(r'\textit{khəmX} ‘a board', alternate)
        self.assertNotIn('\n埳\n', body)

    def test_shi_labels_the_county_spelling_and_keeps_both_needle_senses(self):
        body = self.entry('37-03')
        juice, needle = body.split('\n汁\n', 1)[1].split('\n針\n', 1)
        self.assertIn(r'\textit{cip} ‘liquid, juice or sap', juice)
        self.assertIn(r'\textit{jip} ‘a spelling used in the county name', juice)
        self.assertIn(r'\textit{cim} ‘a sewing needle', needle)
        self.assertIn(r'\textit{cimH} ‘sew or prick', needle)
        self.assertNotIn('\n拾\n', body)

    def test_da_retains_separate_answer_and_bean_heads_and_tasting_readings(self):
        body = self.entry('37-06')
        answer, bean = body.split(r'\item {\Large{荅}}', 1)
        self.assertIn(r'\textit{təp} ‘answer or respond', answer)
        self.assertIn('\n撘\n', answer)
        self.assertIn(r'\textit{təp} ‘small beans', bean)
        self.assertIn('\n搭\n', bean)
        taste = bean.split('\n嗒\n', 1)[1].split('\n搭\n', 1)[0]
        self.assertIn(r'\textit{təp} ‘lick or taste', taste)
        self.assertIn(r'\textit{thap} ‘forgetful', taste)
        self.assertIn(r'\textit{thəp} ‘as if', taste)

    def test_da_eye_graph_nests_the_whole_dap_compounds(self):
        body = self.entry('37-10')
        eye, reach = body.split(r'\item {\Large{遝}}', 1)
        self.assertIn('\n𥄳\n', eye)
        self.assertIn('\n𣯉\n', eye)
        self.assertIn(r'\textit{thəp} ‘drink or gulp down', reach)
        self.assertIn(r'\textit{theyH} ‘drink without chewing', reach)
        self.assertIn(r'\textit{thwəyH} ‘drink without chewing', reach)
        self.assertIn('\n𣝋\n', reach)
        self.assertNotIn('\n沓\n', body)

    def test_shen_keeps_the_liquid_glosses_and_later_kin_spelling(self):
        body = self.entry('38-13')
        liquid = body.split('\n瀋\n', 1)[1].split('\n㰂\n', 1)[0]
        kin = body.split('\n嬸\n', 1)[1].split('\n讅\n', 1)[0]
        self.assertIn('\n宷\n', body)
        self.assertIn(r'\textit{chimX} ‘juice or liquid', liquid)
        self.assertIn(r'\textit{chimH} ‘put water into a vessel', liquid)
        self.assertIn(r"\textit{śimX} ‘one's father", kin)
        self.assertNotIn(r'\textit{syimX}', kin)
        self.assertNotIn('\n瞫\n', body)

    def test_mian_keeps_both_silk_floss_spellings_and_the_eye_graph(self):
        body = self.entry('23-29')
        inherited, rest = body.split('\n緜\n', 1)
        old, eye = rest.split('\n矊\n', 1)
        self.assertIn(r'\textit{myien} ‘fine silk floss as opposed to coarse floss', inherited)
        self.assertIn(r'\textit{myien} ‘fine silk floss as opposed to coarse floss', old)
        self.assertIn(r'\textit{myien} ‘have dark pupils', eye)
        for graph in ('棉', '矏', '蝒', '𧉄'):
            self.assertNotIn(f'\n{graph}\n', body)

    def test_yan_separates_exact_head_and_river_readings(self):
        body = self.entry('24-14')
        head, rest = body.split('\n嘕\n', 1)
        smile = rest.split('\n蔫\n', 1)[0]
        rivers = body.split('\n漹\n', 1)[1].split('\n䗡\n', 1)[0]
        self.assertIn(r'\textit{qien} ‘where or how', head)
        self.assertIn(r'\textit{yien} ‘a grammatical particle', head)
        self.assertIn(r'\textit{qiən} ‘where or how', head)
        self.assertNotIn(r'\textit{hien}', head)
        self.assertIn(r'\textit{hien} ‘smile or laugh', smile)
        self.assertIn(r'\textit{yien} ‘a river said to rise in Xihe', rivers)
        self.assertIn(r'\textit{qiənH} ‘a river in Yicheng', rivers)

    def test_xian_keeps_the_two_later_rising_cuts_with_the_running_graph(self):
        body = self.entry('24-18')
        head = body.split('\n𢞩\n', 1)[0]
        river, running = body.split('\n瀗\n', 1)[1].split('\n𧾨\n', 1)
        self.assertIn(r'\textit{hiənH} ‘a law or rule', head)
        self.assertIn(r'\textit{henX} ‘flourishing or conspicuous', head)
        self.assertIn(r'\textit{hiənH} ‘a river name', river)
        for reading in ('hiənH', 'hiənX', 'ṅiwənX'):
            self.assertIn(rf'\textit{{{reading}}} ‘show the motion', running)
        self.assertNotIn('\n獻\n', body)

    def test_dan_places_only_the_whole_banner_derivative_under_zhan(self):
        body = self.entry('24-20')
        main, branch = body.split(r'\begin{itemize}', 1)
        banner = branch.split(r'\end{itemize}', 1)[0]
        self.assertIn('\n栴\n', main)
        self.assertIn(r'\textit{cien} ‘forehead', main)
        self.assertIn(r'\item {\Large{旃}}', banner)
        self.assertIn('\n㮵\n', banner)
        self.assertNotIn('\n旜\n', body)

    def test_xian_separates_county_and_tomb_readings_and_nests_the_sipping_graph(self):
        body = self.entry('24-31')
        head, rest = body.split('\n羡\n', 1)
        county = rest.split('\n𣶙\n', 1)[0]
        self.assertIn(r'\textit{yiy} ‘the county of Shayi in Jiangxia', head)
        self.assertIn(r'\textit{yien} ‘a passage into a tomb', head)
        self.assertIn(r'\textit{yiy} ‘the county of Shayi in Jiangxia', county)
        self.assertNotIn(r'\textit{yien}', county)
        saliva = body.split(r'\item {\Large{㳄}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn('\n𠩗\n', saliva)
        self.assertNotIn('\n𠻤\n', body)

    def test_ran_separates_the_burning_spelling_from_the_particle(self):
        body = self.entry('24-36')
        base, branch = body.split(r'\item {\Large{然}}', 1)
        ran, rest = branch.split('\n燃\n', 1)
        burning = rest.split('\n𤡮\n', 1)[0]
        self.assertIn(r'\textit{ñien} ‘dog meat', base)
        self.assertIn('particle', ran)
        self.assertIn(r'\textit{ñien} ‘burn, the expanded spelling of 然', burning)
        self.assertNotIn('particle', burning)
        voice = body.split('\n嘫\n', 1)[1].split('\n橪\n', 1)[0]
        self.assertIn(r'\textit{ṇaen} ‘a voiced response', voice)
        self.assertIn(r'\textit{ñien} ‘a spoken response', voice)

    def test_nan_keeps_the_rounded_head_and_separates_the_flute_reading(self):
        body = self.entry('24-37')
        head = body.split('\n𡰫\n', 1)[0]
        variant, blush = body.split('\n𧹞\n', 1)[1].split(r'\item {\Large{赧}}', 1)
        self.assertIn(r'\textit{ṇienX} ‘soft or weak', head)
        self.assertIn(r'\textit{ñiwenX} ‘weak', head)
        self.assertIn(r"\textit{ṇienX} ‘of a flute's sound", variant)
        self.assertNotIn(r'\textit{ṇienX}', blush.split(r'\end{itemize}', 1)[0])
        self.assertIn(r'\textit{ṇaenX} ‘warm and damp', blush)
        self.assertIn(r'\textit{naenH} ‘slightly red', blush)

    def test_fan_keeps_the_foot_plant_and_hand_glosses_on_their_own_graphs(self):
        body = self.entry('24-51')
        head, rest = body.split('\n𨆌\n', 1)
        foot, rest = rest.split('\n薠\n', 1)
        plant, hand = rest.split('\n𢶃\n', 1)
        self.assertIn(r'\textit{biən} ‘be troubled or weary', head)
        self.assertIn(r'\textit{biən} ‘a foot with a pattern', foot)
        self.assertIn(r'\textit{biən} ‘a plant resembling 蘋', plant)
        self.assertIn(r'\textit{biən} ‘rub or knead', hand)

    def test_ban_distinguishes_the_jade_token_and_mottling_spellings(self):
        body, commentary = self.entry('24-53').split(r'\par ', 1)
        head, rest = body.split('\n𤦦\n', 1)
        colloquial, rest = rest.split('\n斑\n', 1)
        mottled, alternate = rest.split('\n辬\n', 1)
        self.assertIn(r'\textit{paen} ‘partition or distribute jade tokens', head)
        self.assertIn('the colloquial spelling of 班', colloquial)
        self.assertIn(r'\textit{paen} ‘mottled', mottled)
        self.assertIn(r'\textit{paen} ‘mottled', alternate)
        self.assertNotIn('\n斒\n', body)
        self.assertIn('rather than as an independent head', commentary)

    def test_kuan_keeps_the_departing_metalworking_and_fish_glosses_separate(self):
        body = self.entry('25-06').split(r'\par ', 1)[0]
        _, rest = body.split('\n窾\n', 1)
        hollow, rest = rest.split('\n䥗\n', 1)
        metal, fish = rest.split('\n䲌\n', 1)
        self.assertIn(r'\textit{khwanX} ‘empty or hollow', hollow)
        self.assertNotIn(r'\textit{khwanH}', hollow)
        self.assertIn(r'\textit{khwanX} ‘in the metalworking expression', metal)
        self.assertIn(r'\textit{khwanH} ‘heat or roast iron', metal)
        self.assertIn(r'\textit{khwanX} ‘a kind of fish', fish)
        self.assertIn(r'\textit{khwanH} ‘the sound of a fish striking a net', fish)

    def test_huan_nests_the_hip_and_body_spellings_under_kuan(self):
        body = self.entry('25-07').split(r'\par ', 1)[0]
        animal, branch = body.split(r'\item {\Large{寬}}', 1)
        wide, rest = branch.split('\n髖\n', 1)
        bone, flesh = rest.split('\n臗\n', 1)
        self.assertIn(r'\textit{ḫwan} ‘a mountain goat', animal)
        self.assertNotIn('\n雈\n', animal)
        self.assertIn(r'\textit{khwan} ‘be generous', wide)
        self.assertIn(r'\textit{khwan} ‘the hinge of the thighs', bone)
        self.assertIn(r'\textit{khwən} ‘the body or buttocks, also written 臗', bone)
        self.assertIn(r'\textit{khwən} ‘the body or buttocks', flesh)
        self.assertIn(r'\textit{khwan} ‘the hinge of the thighs', flesh)

    def test_guan_nests_the_gate_under_the_weaving_graph_and_keeps_bow_distinct(self):
        body, commentary = self.entry('25-09').split(r'\par ', 1)
        hair, branch = body.split(r'\item {\Large{𢇇}}', 1)
        weaving, gate = branch.split('\n關\n', 1)
        gate, variant = gate.split('\n関\n', 1)
        self.assertIn(r'\textit{kwaenH} ‘a child', hair)
        self.assertIn(r'\textit{kwaen} ‘thread the shuttle', weaving)
        self.assertIn(r'\textit{kwaen} ‘a bar across a door', gate)
        self.assertIn(r'\textit{qwaen} ‘bend or draw a bow', gate)
        self.assertNotIn(r'\textit{qwaen}', variant)
        self.assertIn('exact head for it is 彎', commentary)

    def test_luan_keeps_order_and_disorder_on_their_attested_spellings(self):
        body = self.entry('25-33').split(r'\par ', 1)[0]
        head, rest = body.split('\n𤔐\n', 1)
        older, rest = rest.split('\n亂\n', 1)
        luan, rest = rest.split('\n乱\n', 1)
        colloquial, troubled = rest.split('\n𢿢\n', 1)
        self.assertIn(r'\textit{lwanH} ‘put in order or regulate', head)
        self.assertIn('the old spelling of 𤔔', older)
        self.assertIn(r'\textit{lwanH} ‘put in order; disorder', luan)
        self.assertIn('a colloquial spelling cited under 亂', colloquial)
        self.assertIn(r'\textit{lwanH} ‘be troubled or harassed', troubled)
        self.assertNotIn('\n灓\n', body)

    def test_quan_distinguishes_the_three_spring_readings_from_the_silk_thread(self):
        body = self.entry('25-40').split(r'\par ', 1)[0]
        spring, rest = body.split('\n洤\n', 1)
        alternate, rest = rest.split('\n灥\n', 1)
        triple, tail = rest.split('\n葲\n', 1)
        _, thread = tail.split('\n線\n', 1)
        self.assertIn(r'\textit{dziwen} ‘a spring or source of water; also a name for money', spring)
        self.assertIn(r'\textit{dziwenH} ‘a spring or source of water’', spring)
        self.assertIn('written using 全', alternate)
        self.assertIn(r'\textit{zwin} ‘three communicating springs’', triple)
        self.assertIn(r'\textit{chiwen} ‘three springs’', triple)
        self.assertIn(r'\textit{dziwen} ‘a spring or source of water’', triple)
        self.assertIn(r'\textit{sienH} ‘a thread of silk’', thread)
        self.assertNotIn('\n綫\n', body)

    def test_suan_keeps_the_garlic_spellings_apart_from_the_counting_graphs(self):
        body, commentary = self.entry('25-44').split(r'\par ', 1)
        head, rest = body.split('\n蒜\n', 1)
        garlic, colloquial = rest.split('\n䔉\n', 1)
        self.assertIn(r'\textit{swanH} ‘see clearly or reckon’', head)
        self.assertIn(r'\textit{swanH} ‘garlic, a pungent vegetable’', garlic)
        self.assertIn(r'\textit{swanH} ‘garlic, a colloquial spelling’', colloquial)
        self.assertNotIn('\n筭\n', body)
        self.assertNotIn('\n笇\n', body)
        self.assertIn('狼狄 means of plants, grow sparsely', commentary)

    def test_yi_distinguishes_the_river_from_the_prefecture_and_derivatives(self):
        body = self.entry('26-13').split(r'\par ', 1)[0]
        head, old = body.split('\n𠈽\n', 1)
        old, vocal = old.split('\n咿\n', 1)
        vocal, insect = vocal.split('\n蛜\n', 1)
        insect, river = insect.split('\n洢\n', 1)
        self.assertIn('Yi River and Yi prefecture', head)
        self.assertIn('\n𦯴\n', old)
        self.assertIn(r'\textit{qyiy} ‘a vocal sound', vocal)
        self.assertIn(r'\textit{qyiy} ‘a woodlouse', insect)
        self.assertIn(r'\textit{qyiy} ‘the Yi River in Henan', river)
        self.assertNotIn('prefecture', river)

    def test_private_nests_the_cogon_under_si_and_keeps_mou_distinct(self):
        body = self.entry('26-34').split(r'\par ', 1)[0]
        direct, branch = body.split(r'\begin{itemize}', 1)
        head, stone = direct.split('\n㺨\n', 1)
        self.assertIn(r'\textit{siy} ‘act in one', head)
        self.assertIn(r'\textit{muwX} ‘a spelling of 某', head)
        self.assertIn(r'\textit{siy} ‘a stone resembling jade', stone)
        self.assertNotIn('muwX', stone + branch)
        self.assertIn(r'\item {\Large{私}}', branch)
        self.assertIn('\n𦮺\n', branch)
        self.assertNotIn('\n鋖\n', body)

    def test_spoon_series_does_not_absorb_the_ritual_spelling_under_bi(self):
        body = self.entry('26-37').split(r'\par ', 1)[0]
        spoon, ladle = body.split('\n朼\n', 1)
        self.assertIn(r'\textit{pyiyX} ‘a spoon or ladle', spoon)
        self.assertIn(r'\textit{pyiyX} ‘a wooden ladle for lifting sacrificial meat', ladle)
        self.assertNotIn('\n枇\n', body)
        self.assertNotIn('\n匙\n', body)
        bi = self.entry('26-38').split('\n枇\t', 1)[1].split('\n妣\t', 1)[0]
        self.assertIn(r'\textit{pyiyX}', bi)

    def test_mei_does_not_absorb_the_mobei_stone_spelling(self):
        body, commentary = self.entry('27-13').split(r'\par ', 1)
        self.assertIn(r'\textit{mwəy} ‘a branch or stem', body)
        self.assertNotIn('\n玫\n', body)
        self.assertNotIn('\n玟\n', body)
        self.assertIn('writes the stone word as 玟, not 玫', commentary)
        self.assertIn(r'\gsclink{33-36}', commentary)

    def test_gui_separates_hill_and_plant_glosses_and_their_cuts(self):
        body = self.entry('28-02').split(r'\par ', 1)[0]
        head, old = body.split('\n㱕\n', 1)
        old, hill = old.split('\n巋\n', 1)
        hill, plant = hill.split('\n蘬\n', 1)
        self.assertIn(r'\textit{kiwɨy} ‘return home', head)
        self.assertIn(r'\textit{kiwɨy} ‘return or marry', old)
        self.assertIn(r'\textit{khwiy} ‘a group of low hills', hill)
        self.assertIn(r'\textit{khwiyX} ‘high and steep', hill)
        self.assertNotIn(r'\textit{khiwɨy}', hill)
        for reading in ('khwiy', 'khwiyX', 'khiwɨy'):
            self.assertIn(rf'\textit{{{reading}}} ‘a ', plant)
        self.assertNotIn('\n皈\n', body)

    def test_wei_keeps_the_mountain_word_in_its_separate_cut(self):
        body, commentary = self.entry('28-10').split(r'\par ', 1)
        main, mountain = body.split('\n崴\n', 1)
        self.assertIn(r'\textit{qiwɨy} ‘awe or dignity in bearing', main)
        self.assertIn(r'\textit{qweay} ‘of a mountain', mountain)
        self.assertNotIn(r'\textit{qiwɨy}', mountain)
        self.assertNotIn('\n媁\n', body)
        self.assertNotIn('\n嵔\n', body)
        self.assertIn(r'蝛', main)
        self.assertIn(r'蛜 (\gsclink{26-13})', commentary)

    def test_tui_distinguishes_falling_wind_earth_and_horse_glosses(self):
        body, commentary = self.entry('28-13').split(r'\par ', 1)
        falling, wind = body.split('\n穨\n', 1)
        wind, earth = wind.split('\n墤\n', 1)
        earth = earth.split('\n㿉\n', 1)[0]
        horse = body.split('\n尵\n', 1)[1].split('\n蹪\n', 1)[0]
        self.assertIn(r'\textit{dwəy} ‘fall down', falling)
        self.assertIn(r'\textit{dwəy} ‘a violent wind', wind)
        self.assertIn(r'\textit{dwəy} ‘fall down', earth)
        self.assertIn(r'\textit{khweayH} ‘a clod of earth', earth)
        for reading in ('dwəy', 'ḍweay'):
            self.assertIn(rf'\textit{{{reading}}} ‘of a horse', horse)
        self.assertNotIn('\n頹\n', body)
        self.assertIn('頹 ‘bald’', commentary)

    def test_lei_separates_the_tool_eulogy_and_county_readings(self):
        body, commentary = self.entry('28-17').split(r'\par ', 1)
        tool, eulogy = body.split('\n誄\n', 1)
        eulogy, rest = eulogy.split('\n䒹\n', 1)
        county = rest.split('\n䣂\n', 1)[1].split('\n銇\n', 1)[0]
        self.assertIn(r'\textit{lwiyX} ‘an implement for tilling', tool)
        self.assertIn(r'\textit{lwəyH} ‘a curved wooden tilling implement', tool)
        self.assertIn(r'\textit{lwiyX} ‘a eulogy', eulogy)
        self.assertNotIn(r'\textit{lwəyH}', eulogy)
        for reading in ('lwəyX', 'lwəyH'):
            self.assertIn(rf'\textit{{{reading}}} ‘Leiyang county', county)
        self.assertNotIn('\n耜\n', body)
        self.assertIn('own reading at 詳里', commentary)

    def test_zui_keeps_two_offense_spellings_and_both_mountain_cuts(self):
        body, commentary = self.entry('28-20').split(r'\par ', 1)
        offense, mountain = body.split('\n㠑\n', 1)
        self.assertIn('\n辠\n', offense)
        self.assertEqual(offense.count(r"\textit{dzwəyX} ‘an offense"), 2)
        self.assertNotIn(r'\textit{dzwiyX}', offense)
        self.assertIn(r'\textit{dzwəyX} ‘of mountains, towering or craggy, in 𡼊㠑’', mountain)
        self.assertIn(r'\textit{dzwiyX} ‘of mountains, towering or craggy, in 𡻭㠑’', mountain)
        self.assertIn('not necessarily the motive', commentary)

    def test_bi_separates_the_strong_bow_from_assistance(self):
        body, commentary = self.entry('29-44').split(r'\par ', 1)
        bow, assistance = body.split('\n弼\n', 1)
        self.assertIn(r'\textit{gie} ‘strong’', bow)
        self.assertIn(r'\textit{giaṅX} ‘a strong bow’', bow)
        self.assertNotIn(r'\textit{pit}', bow)
        self.assertEqual(assistance.count(r'\textit{bit}'), 5)
        self.assertNotIn('\n𢘍\n', assistance)
        self.assertIn('Exact 𢘍 also means assist at 房密', commentary)

    def test_fei_distinguishes_the_body_and_lunar_graphs(self):
        body, commentary = self.entry('30-17').split(r'\par ', 1)
        body_word, moon = body.split('\n朏\n', 1)
        self.assertIn(r'\textit{khwət} ‘the buttocks', body_word)
        self.assertNotIn(r'\textit{phiɨyX}', body_word)
        self.assertIn(r'\textit{phiɨyX} ‘the first light of the moon', moon)
        self.assertIn(r"\textit{phəyX} ‘the moon's light", moon)
        self.assertNotIn('\n𦜇\n', body)
        self.assertIn('𦜇 cited as a popular form', commentary)

    def test_kuai_distinguishes_the_grass_sigh_and_bamboo_cuts(self):
        body, commentary = self.entry('31-04').split(r'\par ', 1)
        sigh, rest = body.split('\n蒯\n', 1)
        grass, bamboo = rest.split('\n䈛\n', 1)
        self.assertIn(r'\textit{khweayH} ‘sigh', sigh)
        self.assertIn(r'\textit{khweayH} ‘a kind of thatching grass', grass)
        self.assertNotIn(r'\textit{kwaeyH}', grass)
        self.assertIn(r'\textit{khweayH} ‘a bamboo used for arrows', bamboo)
        self.assertIn(r'\textit{kwaeyH} ‘a kind of bamboo', bamboo)
        self.assertIn('annotated with 邁', commentary)

    def test_yu_keeps_the_herb_gloss_and_nests_full_yu_compounds(self):
        body, commentary = self.entry('31-08').split(r'\par ', 1)
        heads, subseries = body.split(r'\begin{itemize}', 1)
        self.assertIn(r'\textit{qiut} ‘an aromatic herb’', heads)
        self.assertIn('\n欝\n', heads)
        self.assertNotIn('\n灪\n', heads)
        self.assertIn(r'\item {\Large{鬱}}', subseries)
        self.assertIn(r'\textit{qiut} ‘of water, vast or surging', subseries)
        self.assertIn(r'\textit{qiut} ‘smoke or smoky vapour’', subseries)
        self.assertIn('relative chronology', commentary)

    def test_lei_separates_the_category_silk_and_plant_glosses(self):
        body, commentary = self.entry('31-19').split(r'\par ', 1)
        category, rest = body.split('\n頪\n', 1)
        phonetic, rest = rest.split('\n纇\n', 1)
        silk, rest = rest.split('\n蘱\n', 1)
        plant, sacrifice = rest.split('\n禷\n', 1)
        self.assertIn(r'\textit{lwiyH} ‘a kind, class, or category', category)
        self.assertIn(r'\textit{lwayH} ‘hard to understand', phonetic)
        self.assertIn(r'\textit{lwəyH} ‘coarse or knotted silk', silk)
        self.assertIn(r'\textit{lwiyH} ‘a slender rush-like plant', plant)
        self.assertIn(r'\textit{lwəyH} ‘a rush-like plant', plant)
        self.assertIn(r'\textit{lwiyH} ‘a kind of sacrifice', sacrifice)
        self.assertIn('not whole 類', commentary)

    def test_quan_distinguishes_the_aspirated_dog_from_channel_spellings(self):
        body, commentary = self.entry('32-04').split(r'\par ', 1)
        dog, rest = body.split('\n畎\n', 1)
        channels, water = rest.split('\n汱\n', 1)
        self.assertIn(r'\textit{khwenX} ‘a dog', dog)
        self.assertEqual(channels.count(r'\textit{kwenX}'), 3)
        self.assertIn('\n𡿨\n', channels)
        self.assertIn('\n𤰝\n', channels)
        self.assertIn(r'\textit{kwenX} ‘fall or sink', water)
        self.assertIn('The latter two do not contain 犬', commentary)

    def test_yuan_keeps_the_pool_spellings_and_separate_marriage_cut(self):
        body, commentary = self.entry('32-12').split(r'\par ', 1)
        pools, other_cuts = body.split('\n婣\n', 1)
        affinity, extensions = other_cuts.split('\n奫\n', 1)
        for graph in ('𠝃', '囦', '𣶒'):
            self.assertIn(f'\n{graph}\n', pools)
        drum = pools.split('\n鼘\n', 1)[1].split('\n𨓯\n', 1)[0]
        self.assertIn(r'\textit{qwen} ‘the sound of a drum’', drum)
        self.assertIn(r'\textit{qin} ‘the sound of a drum', drum)
        self.assertIn(r'\textit{qyin} ‘marriage or affinity', affinity)
        self.assertNotIn(r'\textit{qwen}', affinity)
        self.assertIn(r'\textit{qwin} ‘spring water’', extensions)
        self.assertIn(r'\textit{qwenH} ‘the curved part of a collar or sleeve’', extensions)
        self.assertIn('Co-rhyming 㾓, 弲, 剈 and 蜎 contain 肙', commentary)

    def test_tian_separates_tun_surname_and_swallowing_cuts(self):
        body, commentary = self.entry('32-15').split(r'\par ', 1)
        tun = body.split('\n吞\n', 1)[1].split('\n祆\n', 1)[0]
        self.assertIn(r'\textit{then} ‘a surname’', tun)
        self.assertIn(r'\textit{thən} ‘swallow or gulp down’', tun)
        self.assertIn(r'\textit{thenX} ‘an earthworm', body)
        self.assertNotIn('\n忝\n', body)
        self.assertIn('36-17 (K. 1247c)', commentary)

    def test_shen_keeps_the_groaning_variant_and_distinct_che_compound(self):
        body, commentary = self.entry('32-23').split(r'\par ', 1)
        groan, delighted = body.split('\n𠲳\n', 1)[1].split('\n𨌈\n', 1)
        self.assertIn(r'\textit{śin} ‘moan or groan', groan)
        self.assertIn(r'\textit{den} ‘look delighted', delighted)
        self.assertNotIn(r'\textit{śin}', delighted)
        self.assertIn('where 呻 uses 申', commentary)

    def test_yin_keeps_thunder_distinct_from_the_abundance_and_color_cuts(self):
        body, commentary = self.entry('33-09').split(r'\par ', 1)
        yin, rest = body.split('\n慇\n', 1)
        self.assertIn(r'\textit{qiɨn} ‘numerous', yin)
        self.assertIn(r'\textit{qean} ‘dark red’', yin)
        self.assertIn(r'\textit{qiɨnX} ‘resound, as thunder’', yin)
        self.assertIn(r'\textit{qiɨnX} ‘the sound of thunder’', rest.split('\n磤\n', 1)[1])
        self.assertIn('Do not give 殷 itself a third exact head', commentary)

    def test_k1251_headings_exclude_the_misassigned_yu_graph(self):
        seal = self.entry('32-11').split(r'\par ', 1)[0]
        rush = self.entry('32-27').split(r'\par ', 1)[0]
        self.assertIn(r'\huge{印}', seal)
        self.assertIn(r'\textit{qyinH} ‘a fish described as bearing a mark like a seal’', seal)
        self.assertIn(r'\huge{藺}', rush)
        self.assertIn(r'\item {\Large{閵}}', rush)
        self.assertIn(r'\textit{linH} ‘run over with a vehicle', rush)
        self.assertNotIn('覦', seal + rush)
        self.assertIn('\n覦\t', self.entry('10-23'))

    def test_k1257_preserves_readings_at_their_separate_headings(self):
        xi = self.entry('29-33').split(r'\par ', 1)[0]
        self.assertIn('\n蟋\n', xi)
        for graph in '溢鎰欥騭觱戌怴':
            self.assertNotIn(f'\n{graph}\n', xi)
        yu, yue = self.entry('29-22'), self.entry('29-20')
        self.assertIn(r'\textit{yit} ‘a particle', yu)
        self.assertIn(r'\textit{yiwit} ‘a particle', yu)
        self.assertIn(r'\textit{yit} ‘a unit of weight', yue)
        self.assertIn(r'\textit{cit} ‘a male horse', self.entry('05-14'))

    def test_k1241_restores_xi_and_keeps_displaced_readings_in_their_own_series(self):
        xi = self.entry('26-05').split(r'\par ', 1)[0]
        self.assertIn(r'\huge{兮}', xi)
        self.assertIn('\n盻\n', xi)
        for series, graph in [('26-03', '計'), ('26-11', '醯'), ('29-14', '替'),
                              ('29-24', '盭'), ('07-02', '繼'), ('07-23', '荔')]:
            self.assertNotIn(graph, xi)
            self.assertIn(f'\\huge{{{graph}}}', self.entry(series))
        li = self.entry('29-24')
        self.assertIn(r'\textit{let} ‘a color used for seal ribbons’', li)
        self.assertIn(r'\textit{leyH} ‘perverse or obstinate', li)
        self.assertIn('\n隸\n', self.entry('30-11'))
        self.assertIn('\n沴\n', self.entry('33-15'))
        self.assertIn('\n細\n', self.entry('32-34'))

    def test_wen_keeps_the_cited_and_exact_stone_readings_of_wen(self):
        body = self.entry('33-36').split(r'\par ', 1)[0]
        self.assertRegex(body, r"\n玟[^\n]*\n[^\n]*\n\\textit\{min\} ‘a fine stone ranked below jade,"
                               r"[^\n]*\n\\textit\{mwəy\} ‘a kind of fine stone, in 玟瑰’")
        mai = self.entry('27-13').split(r'\par ', 1)[0]
        self.assertNotRegex(mai, r'\n[玟玫]')

    def test_chapter_33_preserves_distinct_witnesses_and_the_bin_branch(self):
        yin = self.entry('33-10').split(r'\par ', 1)[0]
        self.assertRegex(yin, r'\n𡁋\n[^\n]+\n\\textit\{qwənX\} ‘a small mouth')
        self.assertRegex(yin, r'\n䭡\n[^\n]+\n\\textit\{qwənH\} ‘visit[^\n]+\n'
                              r'\\textit\{qənH\} ‘full')
        self.assertRegex(self.entry('33-11'), r'\n錪\n[^\n]+\n\\textit\{tenX\}[^\n]+\n\\textit\{thenX\}')
        self.assertRegex(self.entry('33-18'), r'\n酳\n[^\n]+\n\\textit\{yinH\} ‘rinse the mouth with wine')
        fen = self.entry('33-34').split(r'\par ', 1)[0]
        self.assertRegex(fen, r'\\item \{\\Large\{彬\}\}[\s\S]+?\n霦\n[^\n]+\n\\textit\{pin\} ‘the shine of jade')

    def test_hair_readings_are_split_between_biao_and_shan(self):
        primary, commentary = self.entry('13-71').split(r'\par ', 1)
        self.assertIn(r'\textit{pyiew} ‘the appearance of long hair’', primary)
        self.assertIn(r'\textit{pyiw} ‘hair hanging down’', primary)
        self.assertNotIn(r'\textit{ṣaem}', primary)
        self.assertIn(r'\gsclink{36-24}', commentary)
        self.assertIn('the received head is 淲, which explicitly cites 滮', commentary)
        shan = self.entry('36-24').split(r'\par ', 1)[0]
        self.assertIn(r'\huge{彡}', shan)
        self.assertRegex(shan, r'\n髟\n[^\n]+\n\\textit\{ṣaem\} ‘a roof wing')
        self.assertNotRegex(shan, r'\\textit\{pyi(?:ew|w)\}')
        reference = self.entry('16-36')
        self.assertIn(r'\gsclink{13-71}', reference)
        self.assertIn(r'\gsclink{36-24}', reference)
        self.assertNotIn(r'\textit{', reference)

    def test_louse_nose_cutting_and_drinking_readings_keep_their_own_headings(self):
        for series, head, reading, donor in [
            ('29-35', '蝨', 'ṣit', '32-35'),
            ('30-08', '劓', 'ṅiyH', '29-39'),
        ]:
            self.assertIn(f'\\huge{{{head}}}', self.entry(series))
            self.assertIn(f'\\textit{{{reading}}}', self.entry(series))
            self.assertNotIn(f'\n{head}\n', self.entry(donor))
            self.assertIn(f'\\gsclink{{{series}}}', self.entry(donor))
        causative = self.entry('38-08').split(r'\par ', 1)[0]
        self.assertIn(r'\textit{qimH} ‘give to drink;', causative)
        self.assertNotIn(r'\textit{qimX}', causative)
        self.assertRegex(self.entry('38-03'), r'\n飲[^\n]*\n[^\n]+\n\\textit\{qimX\}')

    def test_tu_distinguishes_the_dog_spellings_and_preserves_direct_compounds(self):
        body = self.entry('31-12').split(r'\par ', 1)[0]
        self.assertRegex(body, r'\n宊\n[^\n]+\n\\textit\{thwət\}')
        self.assertIn(r'\textit{dwət} ‘burst out or strike against', body)
        self.assertRegex(body, r'\n𦔅\n[^\n]+\n\\textit\{dwət\} ‘plough')
        self.assertRegex(body, r'\n𦩤\n[^\n]+\n\\textit\{dwət\} ‘a fishing boat')

    def test_tian_keeps_the_vegetable_and_field_witnesses_separate(self):
        body = self.entry('36-17').split(r'\par ', 1)[0]
        self.assertRegex(body, r'\n菾\n[^\n]+\n\\textit\{dem\} ‘a kind of vegetable’')
        self.assertRegex(body, r'\n𤲖\n[^\n]+\n\\textit\{thenX\} ‘deer tracks')
        self.assertNotIn('\n舔\n', body)
        self.assertNotIn(r'\huge{忝}', self.entry('32-15'))

    def test_yuan_cuan_and_cuan_keep_distinct_exact_compounds(self):
        self.assertRegex(self.entry('25-18'), r'\n𩌑\n[^\n]+\n\\textit\{qiwənX\} ‘a measure for goods')
        self.assertRegex(self.entry('25-36'), r'\n鑹\n[^\n]+\n\\textit\{tshwanH\} ‘a small lance or spear’')
        self.assertRegex(self.entry('25-37'), r'\n𩎑\n[^\n]+\n\\textit\{tswan\} ‘leather lashings')

    def test_sui_and_shuai_keep_their_own_sacrificial_compounds(self):
        sui = self.entry('31-21').split(r'\par ', 1)[0]
        self.assertRegex(sui, r'\n𧑎\n[^\n]+\n\\textit\{tshiweyH\} ‘an insect’')
        self.assertRegex(sui, r'\n𥛁\n[^\n]+\n\\textit\{khiwenH\} ‘sacrifice')
        self.assertRegex(self.entry('31-24'), r'\n𦝭\n[^\n]+\n\\textit\{lwiyH\} ‘a blood sacrifice’')
        self.assertNotIn('\n𦝭\n', self.entry('31-23').split(r'\par ', 1)[0])

    def test_ta_assigns_the_level_reading_to_ta_not_di(self):
        body = self.entry('18-09')
        di, ta = body.split('\n地', 1)[1].split('\n他\t', 1)
        self.assertIn(r'\textit{diyH}', di)
        self.assertNotIn(r'\textit{tha}', di)
        self.assertIn(r"\textit{tha} ‘other, a common spelling of 佗’", ta.split('\n髢', 1)[0])

    def test_ta_distinguishes_the_reading_sets_of_the_two_snake_spellings(self):
        body = self.entry('18-09')
        she = body.split('\n蛇\t', 1)[1].split('\n鉈', 1)[0]
        variant = body.split('\n虵\n', 1)[1].split('\n駝', 1)[0]
        self.assertIn(r"\textit{tha} ‘a snake, also written 它’", she)
        self.assertIn(r"\textit{yaeX} ‘in the compound surname 虵咥’", variant)
        self.assertNotIn(r'\textit{tha}', variant)

    def test_ta_indexes_the_exact_witness_spellings_for_deceive_and_rudder(self):
        body = self.entry('18-09').split(r'\par ', 1)[0]
        shuo = body.split('\n詑\n', 1)[1].split('\n䬁\n', 1)[0]
        for reading in ('yie', 'hie', 'da', 'thwa', 'daX'):
            self.assertIn(rf"\textit{{{reading}}} ‘", shuo)
        self.assertRegex(body, r"\n柁\n[^\n]+\n\\textit\{daX\} ‘a wooden rudder, also written 舵’")
        self.assertRegex(body, r"\n㸰\n[^\n]+\n\\textit\{dwa\} ‘an ox without horns’;\n"
                               r"\\textit\{khwa\} ‘an ox without horns’")

    def test_ta_indexes_the_exact_pool_readings_and_shi_descendants(self):
        body = self.entry('18-09').split(r'\par ', 1)[0]
        pool = body.split('\n池\t', 1)[1].split('\n竾', 1)[0]
        self.assertIn(r"\textit{ḍie} ‘a pool of standing water; a surname’", pool)
        self.assertIn(r"\textit{da} ‘in 虖池, a name of a river in Bingzhou’", pool)
        subgroup = body.split(r'\item {\Large{施}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertRegex(subgroup, r"\n箷\n[^\n]+\n\\textit\{yie\} ‘a rack for clothes’")
        spear = subgroup.split('\n鍦\n', 1)[1].split('\n䗐', 1)[0]
        for reading in ('śie', 'jiae', 'śieH'):
            self.assertIn(rf"\textit{{{reading}}} ‘a short spear’", spear)

    def test_ta_indexes_derived_variants_at_their_attested_readings(self):
        body = self.entry('18-09')
        self.assertRegex(body, r"\n𧦭\n[^\n]+\n\\textit\{thwa\} ‘deceive, also written 詑’")
        self.assertRegex(body, r"\n𣵻\n[^\n]+\n\\textit\{daX\} ‘in 瀢沱")
        self.assertNotIn('I need to discuss 它 versus 也', body)

    def test_sha_readings_and_nested_suo(self):
        body = self.entry('18-15')
        inherited, additions = body.split('% Proposed additions', 1)
        sha, shark, suo, sedge = re.split(r'\n(?:鯊|娑|莎)[^\n]*\n', inherited)
        self.assertIn(r"\textit{ṣaeH} ‘to cry hoarsely (of a bird)’", sha)
        self.assertIn(r"\textit{ṣae} ‘a small fish called 吹鯊’", shark)
        self.assertIn(r"\textit{saX} ‘in 馺娑, the name of a palace hall’", suo)
        self.assertIn(r"\textit{ṣae} ‘in 莎雞, a kind of katydid’", sedge)
        self.assertIn(r"\textit{swa} ‘a sedge; also a palm-like tree yielding flour; in 捼莏", sedge)
        self.assertIn(r"\textit{siwe} ‘in 捼莏, to moisten the hands by rubbing’", sedge)
        direct, nested = additions.split(r'\begin{itemize}', 1)
        self.assertRegex(
            direct,
            r"\n魦\n[^\n]*pis:[^\n]*\n\\textit\{ṣae\}[^\n]*\\textit\{swa\} ‘a kind of fish’",
        )
        self.assertNotIn('\n䓾\n', direct)
        self.assertIn(r'\item {\Large{娑}}' + '\n䓾\n', nested)
        self.assertRegex(nested, r"\n䓾\n[^\n]*herb·[^\n]*:fem[^\n]*\n\\textit\{sa\} ‘in 䓾蔢")
        for graph, label, glosses in (
            ('髿', 'crin·', (('ṣae', 'of hair, hanging down'), ('swa', 'the appearance of hair, in 鬖髿'), ('sa', 'the appearance of hair'))),
            ('䯯', 'crin·', (('ṣae', 'of hair, hanging down, also written 髿'),)),
            ('粆', 'oryz·', (('ṣae', 'cane syrup or candy, also written 沙'),)),
            ('䩖', 'cori·', (('ṣae', 'in 𩌍䩖, a kind of boot'), ('sa', 'in 䩖鞄, a musical instrument'))),
            ('𩊮', 'cori·', (('ṣae', 'in 𩌍𩊮, a kind of shoe'), ('sa', 'in 𩊮鞄, a musical instrument, also said to be a horse’s tail'))),
            ('䤬', 'met·', (('sa', 'in 䤬鑼, a copper implement'), ('ṣae', 'in 䤬鑼, a copper implement'))),
        ):
            with self.subTest(graph=graph):
                transliteration, readings = direct.split(f'\n{graph}\n', 1)[1].splitlines()[:2]
                self.assertIn(label, transliteration)
                for reading, gloss in glosses:
                    self.assertIn(rf"\textit{{{reading}}} ‘{gloss}’", readings)

    def test_jun_branch_keeps_its_inherited_transliteration(self):
        body = self.entry('34-23')
        junzi = body.split(r'\item {\Large{夋}}', 1)[1]
        branch = junzi.split(r'\item {\Large{俊}}', 1)[1].split(r'\end{itemize}', 1)[0]
        jun, herb = branch.split('\n葰\n', 1)
        herb, bamboo = herb.split('\n䈗\n', 1)
        self.assertIn(r'\textsuperscript{hom·}lur}', jun)
        self.assertIn(r'\textit{tswinH}', jun)
        self.assertIn(r'\textsuperscript{herb·}lur}', herb)
        for reading in ('swiy', 'swaX', 'ṣwaeX', 'tswinH'):
            self.assertIn(rf"\textit{{{reading}}} ‘", herb)
        self.assertIn(r'\textsuperscript{bamb·}lur}', bamboo)
        self.assertIn(r"\textit{swaX} ‘a kind of bamboo’", bamboo)
        self.assertIn(r'\gsclink{19-22}', body)
        self.assertIn('pairs 葰 and 𦹿 as spellings of the county name', body)
        self.assertNotIn('\n𦹿\n', body)

    def test_yun_series_distinguishes_the_jin_jiang_ding_transcriptions(self):
        body = self.entry('34-23')
        self.assertIn('韓城鼎 (晉姜鼎, 集成 2826)', body)
        self.assertIn('劉敞 writes 畯, while 楊南仲 writes 㽙 and tentatively reads it as 允', body)

    def test_qian_preserves_guangyun_reading_and_adds_jiyun_readings(self):
        body = self.entry('34-23')
        qian = body.split('\n悛\t%quan1\n', 1)[1].split('\n狻\t', 1)[0]
        self.assertIn(r"\textit{tshiwen} ‘to change or stop’;", qian)
        self.assertIn(r'\textit{tshwin} ‘to change’;', qian)
        self.assertIn(r'\textit{swin} ‘variant of 恂 (faithful)’;', qian)

    def test_yun_series_keeps_glosses_with_their_readings(self):
        body = self.entry('34-23').split(r'\item {\Large{夋}}', 1)[1]
        for marker, readings in (
            ('\n踆\t', (('dzwən', 'to kick back at someone'), ('tshwin', 'to withdraw, also written 𠣟'), ('tṣwin', 'variant of 竣 (crouching or lying low)'), ('tswən', 'to squat, as in the Zhuangzi'))),
            ('\n捘\t', (('tswəyH', 'to push'), ('tswənH', 'to push, as in the Zuozhuan account of 涉佗 taking the lord of 衞 by the hand'), ('tshwin', 'to push'))),
            ('\n逡\t', (('swinH', 'in 逡遒, a county name in 淮南; swift, as in 逡奔走 in the Liji'), ('tshwin', 'to withdraw, in 逡巡'))),
            ('\n㕙\t', (('tshwin', 'a crafty hare, as in 東郭㕙'), ('tswinH', 'a crafty hare'), ('swinH', 'a crafty hare'))),
            ('\n焌\t', (('tswinH', 'to kindle a fire'), ('tswənH', 'to kindle a fire, as in the 周禮 account of divination'), ('tshwit', 'to burn; also for a fire to go out'))),
            ('\n畯\t', (('tswinH', 'a farmer; in the Odes commentary, a field official'),)),
            ('\n餕\t', (('tswinH', 'leftover food'),)),
            ('\n駿\t', (('tswinH', 'an outstanding horse, as in King Mu’s eight steeds'), ('swinH', 'great, also written 峻'))),
            ('\n浚\t', (('swinH', 'a river in 衞; also in the county name 浚儀; to draw water out; deep, in the Odes, also written 濬'), ('tswinH', 'in 浚稽, a mountain name in Xiongnu territory'))),
            ('\n峻\t', (('swinH', 'high, long, precipitous, steep or swift, also written 𡺲'), ('tswinH', 'great, as in 峻德; also written 駿'))),
            ('\n狻\t', (('swan', 'in 狻猊, a lion or fierce beast'), ('swinH', 'of a dog, fierce or impetuous'))),
            (r'\item {\Large{酸}}', (('swan', 'vinegar'),)),
            ('\n䘒\t', (('tswəy', 'an infant’s penis, as in the Laozi, also written 脧 or 𡱥'),)),
            ('\n朘\t', (('tswəy', 'an infant’s penis, also written 䘒'), ('tsiwen', 'to contract or shrink'), ('siwen', 'to shrink'))),
            ('\n竣\t', (('tshwin', 'to stop, to squat, or to change'), ('tshiwen', 'to withdraw after finishing a task; also to change'), ('tṣwin', 'crouching or lying low, also written 踆 or 𠣟'))),
            (r'\item {\Large{俊}}', (('tswinH', 'a person of outstanding ability'), ('swinH', 'a talented person'), ('śiwinH', 'variant of 舜 (䑞), a trailing plant'))),
        ):
            with self.subTest(graph=marker):
                block = body.split(marker, 1)[1].splitlines()[2:2 + len(readings)]
                for line, (reading, gloss) in zip(block, readings, strict=True):
                    expected = rf"\textit{{{reading}}}" + (f" ‘{gloss}’" if gloss else "")
                    self.assertTrue(line.startswith(expected + ';'), line)

    def test_direct_yun_members_keep_their_distinct_readings(self):
        body = self.entry('34-23').split(r'\item {\Large{夋}}', 1)[0]
        self.assertIn(r"\textit{yiwinX} ‘to be trustworthy’;", body.split('\n㽙\t', 1)[0])
        for graph, readings in (
            ('㽙', (('yiwinX', 'old spelling of 允 in the Zihui bu'),)),
            ('狁', (('yiwinX', 'in 獫狁, the name of a people'),)),
            ('鈗', (('yiwinX', 'a weapon carried by a court attendant'), ('yiweyH', 'a weapon carried by a court attendant, also written 鏸'), ('dwayH', 'a type of spear, also written 銳'))),
            ('𡴞', (('yiwinX', 'to advance'),)),
            ('吮', (('źiwinX', 'to lick'), ('dziwenX', 'to suck'), ('yiwenX', 'to suck'), ('jiwenX', 'to lick'))),
            ('沇', (('yiwenX', 'another name for the 濟 River, which rises at 王屋山, also written 渷'), ('yiwinX', 'a river name'))),
        ):
            with self.subTest(graph=graph):
                block = body.split(f'\n{graph}\t', 1)[1].splitlines()[2:2 + len(readings)]
                for line, (reading, gloss) in zip(block, readings, strict=True):
                    self.assertTrue(line.startswith(rf"\textit{{{reading}}} ‘{gloss}’;"), line)

    def test_attested_yun_additions_stay_above_the_junzi_branch(self):
        body = self.entry('34-23')
        direct, nested = body.split(r'\item {\Large{夋}}', 1)
        for graph, label, forms in (
            ('玧', 'gem', ('yiwinX', 'yiwen', 'mwən')),
            ('馻', 'equ', ('yiwinX', 'yiwenX')),
            ('𧉃', 'serp', ('yiwinX',)),
            ('抁', 'man', ('yiwenX', 'dziwenX')),
            ('阭', 'tum', ('yiwinX', 'yiwenX', 'dziwenX', 'ywəyX')),
        ):
            with self.subTest(graph=graph):
                block = direct.split(f'\n{graph}\n', 1)[1].splitlines()
                self.assertIn(rf'\textsuperscript{{{label}·}}lur', block[0])
                for line, form in zip(block[1:1 + len(forms)], forms, strict=True):
                    self.assertTrue(line.startswith(rf'\textit{{{form}}} ‘'), line)
                self.assertNotIn(f'\n{graph}\n', nested)

    def test_qun_members_preserve_component_order_and_rhyme_readings(self):
        body = self.entry('34-23')
        outer, nested = body.split(r'\item {\Large{夋}}', 1)
        qun, jun = nested.split(r'\item {\Large{俊}}', 1)
        for graph, root, forms in (
            ('皴', r'lur\textsuperscript{·pell}', ('tshwin',)),
            ('唆', r'\textsuperscript{or·}lur', ('swa',)),
            ('晙', r'\textsuperscript{sol·}lur', ('swinH', 'tswinH')),
            ('鵕', r'lur\textsuperscript{·av}', ('swinH',)),
        ):
            with self.subTest(graph=graph):
                block = qun.split(f'\n{graph}\n', 1)[1].splitlines()
                self.assertIn(root, block[0])
                for line, form in zip(block[1:1 + len(forms)], forms, strict=True):
                    self.assertTrue(line.startswith(rf'\textit{{{form}}} ‘'), line)
                self.assertNotIn(f'\n{graph}\n', outer + jun)

    def test_qun_closeout_distinguishes_nested_and_variant_graphs(self):
        body = self.entry('34-23')
        acidity = body.split(r'\item {\Large{酸}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn(r"\textit{swan} ‘vinegar’;", acidity.split('\n𩆑\n', 1)[0])
        self.assertIn(r"\textit{swan} ‘light rain’;", acidity.split('\n𩆑\n', 1)[1])
        hare = body.split('\n㕙\t', 1)[1].splitlines()[1]
        self.assertIn(r'\textsuperscript{·lepus}', hare)
        chase = body.split('\n䞭\n', 1)[1].splitlines()[1:3]
        self.assertEqual(chase, [
            r"\textit{tshiuwH} ‘to advance’;",
            r"\textit{tshwin} ‘to walk briskly’;",
        ])
        for variant in ('𠣟', '脧', '𡱥', '傻', '濬', '儁'):
            self.assertNotIn(f'\n{variant}\n', body)

    def test_suo_branch_and_its_attested_readings(self):
        body = self.entry('19-22')
        inherited, additions = body.split('% Proposed additions', 1)
        head, jade = inherited.split('\n瑣\t', 1)
        self.assertIn('U+27D2A.png', head)
        self.assertIn(r"\textit{swaX} ‘sound of shells’", head)
        self.assertNotIn(r"\textit{swaeX};", jade)
        self.assertIn(r"\textit{swaX} ‘small, minute; in 青瑣’", jade)
        for graph, label, reading, gloss in (
            ('鎖', 'met', 'swaX', 'iron lock or chain'),
            ('溑', 'aq', 'swaX', 'river name'),
            ('䵀', 'trit', 'swaX', 'wheat bran or fragments'),
            ('䐝', 'carn', 'swaX', 'a kind of fat (Duan’s reading of the Shuowen gloss)'),
            ('𩹳', 'pis', 'swaX', 'fish name'),
            ('𥔭', 'lap', 'swaX', 'small stone'),
            ('𢱡', 'man', 'swaX', 'to move'),
        ):
            self.assertRegex(
                additions,
                rf'\n{graph}[^\n]*\n[^\n]*{label}·[^\n]*\n'
                rf"\\textit\{{{reading}\}} ‘{re.escape(gloss)}’",
            )
        bran = additions.split('\n䵀\n', 1)[1].split('\n䐝\n', 1)[0]
        self.assertIn(r"\textit{swaH} ‘coarse flour’", bran)
        fat = additions.split('\n䐝\n', 1)[1].split('\n𩹳\n', 1)[0]
        self.assertIn(r"\textit{swaH} ‘thick fat’", fat)
        self.assertRegex(additions, r"\n䣔\n[^\n]*·urb[^\n]*\n\\textit\{swaX\} ‘name of a pavilion")
        self.assertNotIn('\n䈗\n', additions)
        self.assertNotIn('\n葰\n', additions)
        for series, head, member in [('16-08', '号', '鴞'), ('16-27', '擾', '獶')]:
            unrelated = self.entry(series)
            self.assertIn(head, unrelated)
            self.assertIn(member, unrelated)
            for graph in '𧴪瑣鎖':
                self.assertNotIn(graph, unrelated)

    def test_hao_readings_and_received_graphic_branches(self):
        body = self.entry('16-08').split(r'\par ', 1)[0]
        direct, branch = body.split(r'\item {\Large{號}}', 1)
        branch = branch.split(r'\end{itemize}', 1)[0]
        self.assertRegex(direct, r"\n𩨴\n[^\n]+\n\\textit\{yiewX\} ‘shoulder bone’")
        self.assertRegex(direct, r"\n𨚙\n[^\n]+\n\\textit\{yiew\}[^\n]+\n\\textit\{ḫaw\}")
        self.assertRegex(branch, r"\\textit\{ḫaw\} ‘call loudly[^\n]+\n\\textit\{ḫawH\} ‘summon")
        for graph in '𣘫饕𤩭㙱':
            self.assertIn(f'\n{graph}\n', branch)
            self.assertNotIn(f'\n{graph}\n', direct)

    def test_rao_and_you_keep_the_two_readings_and_graphic_branches(self):
        rao = self.entry('16-27')
        you = self.entry('13-14')
        direct, branch = rao.split(r'\item {\Large{夒}}', 1)
        branch = branch.split(r'\end{itemize}', 1)[0]
        self.assertRegex(direct, r"\n獶[^\n]*\n[^\n]+\n\\textit\{naw\} ‘monkey’")
        self.assertRegex(you, r"\n獶\n[^\n]+\n\\textit\{qiuw\} ‘a kind of dog")
        self.assertRegex(you, r"\n𤛾\n[^\n]+\n\\textit\{ñiewX\} ‘of an ox")
        self.assertRegex(branch, r"\n㹛\n[^\n]+\n\\textit\{ñiew\}[^\n]+\n\\textit\{ñiewX\}")
        self.assertIn(r"\textit{nəwṅ} ‘a rapacious animal; a monkey’", branch)
        self.assertRegex(branch, r"\n獿\n[^\n]+\n(?:\\textit\{[^}]+\}[^\n]+\n){2}"
                                 r"\\textit\{ṇaew\} ‘of a dog, to bark’;\n\\textit\{nwəy\} ‘a skilled plasterer’")
        self.assertNotIn('\n𤛾\n', rao)
        self.assertNotIn('\n㹛\n', you)

    def test_you_distinguishes_the_received_spellings_and_readings(self):
        body = self.entry('13-14').split(r'\par ', 1)[0]
        self.assertRegex(body, r"\n𢝊\n[^\n]+\n\\textit\{qiuw\} ‘worry; grief’")
        self.assertRegex(body, r"\n懮[^\n]*\n[^\n]+\n\\textit\{qiuwX\} ‘unhurried[^\n]+\n"
                               r"\\textit\{qiuw\} ‘worry, also written 𢝊’")
        self.assertRegex(body, r"\n耰[^\n]*\n[^\n]+\n\\textit\{qiuw\} ‘cover seed with earth’")
        self.assertRegex(body, r"\n櫌\n[^\n]+\n\\textit\{qiuw\} ‘a hoe; a mallet for breaking clods’")

    def test_sha_keeps_the_two_guangyun_rising_readings_of_the_place_name(self):
        body = self.entry('18-15').split(r'\par ', 1)[0]
        stone = body.split('\n硰\n', 1)[1].split('\n𠈱\n', 1)[0]
        for reading in ('ṣae', 'tshaX', 'tswaX', 'tshwaX', 'swaH', 'tshwaH', 'tswaH'):
            self.assertIn(rf"\textit{{{reading}}} ‘in 硰石", stone)
        self.assertRegex(body, r"\n𣜤\n[^\n]+\n\\textit\{swa\} ‘a weaving shuttle, also written 梭’")

    def test_yu_keeps_the_legacy_image_and_distinguishes_the_oak_and_shuttle(self):
        body = self.entry('01-43').split(r'\par ', 1)[0]
        self.assertEqual(body.count('U+24282.png'), 1)
        self.assertNotIn('\n𨑦\n', body)
        self.assertRegex(body, r"U\+24282\.png[^\n]*\n[^\n]+\n\\textit\{ziə\} ‘walk unhurriedly")
        self.assertRegex(body, r"\n杼[^\n]*\n[^\n]+\n\\textit\{ḍiəX\} ‘a weaving shuttle’[^\n]*\n"
                               r"[^\n]*\n\\textit\{jiəH\} ‘a trough for draining water’[^\n]*\n"
                               r"[^\n]*\n\\textit\{jiəX\} ‘an oak’")
        self.assertRegex(body, r"\n芧[^\n]*\n[^\n]+\n\\textit\{ziəX\} ‘an oak; its acorns’[^\n]*\n"
                               r"\\textit\{ḍiəX\} ‘a plant whose fibres can be made into rope’")

    def test_yu_preserves_the_received_footwear_readings_and_yu_subgroup(self):
        body = self.entry('01-43').split(r'\par ', 1)[0]
        self.assertRegex(body, r"\n𡱣\n[^\n]+\n\\textit\{ziəX\} ‘a kind of shoe’;\n"
                               r"\\textit\{yiəH\} ‘a kind of shoe’")
        self.assertRegex(body, r"\\item \{\\Large\{預\}\}\n[^\n]*·fac[^\n]*\n[^\n]+\n"
                               r"蕷\n[^\n]+\n[^\n]+\n澦\n")

    def test_xiao_compounds_and_separate_sha_series(self):
        body = self.entry('16-09')
        self.assertIn(r"\textit{haewH} ‘be filial, serve one’s parents well’", body)
        for graph, label, first_reading in (
            ('哮', 'or·', 'haew'), ('涍', 'aq·', 'haew'),
            ('庨', 'lax·', 'haew'), ('窙', 'cav˸', 'haew'),
            ('㹲', 'can·', 'haew'), ('酵', 'vin·', 'kaewH'),
        ):
            self.assertRegex(
                body,
                rf'\n{graph}[^\n]*\n[^\n]*{label}[^\n]*\n'
                rf"\\textit\{{{first_reading}\}} ‘",
            )
        self.assertIn(
            "\\textit{haew} ‘river name’;\n\\textit{haewH} ‘river name’;",
            body,
        )
        for graph in '沙鯊娑莎':
            self.assertNotIn(graph, body)
            self.assertIn(graph, self.entry('18-15'))

    def test_xiao_received_animal_spellings_do_not_share_unattested_readings(self):
        body = self.entry('16-09')
        right, left, ugliness = re.split(r'\n(?:𡦳|𡦱|𩳔)\n', body, maxsplit=3)[1:]
        self.assertIn(r'\textit{haewH}', right)
        self.assertIn(r'\textit{kaewH}', right)
        self.assertIn(r'\textit{haewH}', left)
        self.assertNotIn(r'\textit{kaewH}', left)
        self.assertIn(r"\textit{ṅaewH} ‘ugly in appearance’", ugliness)

    def test_xiao_jiyun_pig_variants(self):
        body = self.entry('16-09')
        dog, pig = body.split('\n𧱐\n', 1)
        dog = dog.split('\n㹲\n', 1)[1]
        pig = pig.split('\n酵\n', 1)[0]
        self.assertIn('can·', dog)
        self.assertIn(r"\textit{haewH} ‘the way a pig runs’", dog)
        self.assertIn('porc·', pig)
        self.assertIn(r"\textit{haew} ‘cry of a startled pig, also written 哮’", pig)
        self.assertIn(r"\textit{haewH} ‘the way a pig runs, also written 㹲’", pig)
        self.assertIn('段玉裁 reads the seal as 𡥈聲', body)
        self.assertIn('repeats the phonetic-left spelling at 居效切', body)

    def test_ye_readings_and_distinct_variant_image(self):
        body = self.entry('01-43')
        self.assertEqual(body.count('U+21428.png'), 1)
        ye = body.split('野\t%ye3', 1)[1].split('U+21428.png', 1)[0]
        self.assertIn(r"\textit{yiaeX} ‘open country’", ye)
        self.assertIn(r"\textit{jiəX} ‘open country’", ye)
        self.assertIn('埜\t%ye3', body.split('U+21428.png', 1)[1])

    def test_qie_retains_inherited_cuo_branch_and_attested_descendants(self):
        body = self.entry('01-57')
        head = r'\item {\Large{虘}}'
        _, inherited, added = body.split(head)
        inherited = inherited.split(r'\end{itemize}', 1)[0]
        self.assertIn(r'\textit{dza} ‘fierce, of a tiger’', inherited)
        self.assertIn(r'\textit{tṣae} ‘a sour pear-like fruit’', inherited)
        self.assertIn('U+2A4D0.png', inherited)
        self.assertIn('U+20B6F.png', inherited)
        added = added.split(r'\end{itemize}', 1)[0]
        self.assertRegex(
            added,
            r'\n䶥\n[^\n]*dent·[^\n]*\n'
            r'\\textit\{tṣae\} ‘uneven teeth, in 䶥齖’;\n'
            r'\\textit\{dẓae\} ‘uneven teeth, in 䶥齖’;',
        )
        for character in '㪥皻𤹡𥡧㢒䣜':
            self.assertIn(f'\n{character}\n', added)

    def test_cuo_keeps_readings_with_their_exact_spellings(self):
        body = self.entry('01-57')
        inherited, added = body.split('% Proposed additions', 1)
        fruit = inherited.split('楂\t', 1)[1].split(r'\begin{itemize}', 1)[0]
        self.assertIn(r'\textit{dẓae} ‘floating wood’', fruit)
        pear = inherited.split('樝\t', 1)[1].split('U+20B6F.png', 1)[0]
        self.assertNotIn(r'\textit{dẓae}', pear)
        self.assertIn(r'\textit{tṣiə} ‘uneven teeth’', added.split('\n䶥\n', 1)[1].split('\n皻\n', 1)[0])
        plant = added.split('\n蔖\n', 1)[1].split('\n䠡\n', 1)[0]
        self.assertIn(r'\textit{dza} ‘in 蓾蔖', plant)
        self.assertIn(r'\textit{tshuX} ‘withered grass', plant)

    def test_qie_distinguishes_the_ju_readings_and_variants(self):
        body = self.entry('01-57')
        inherited = body.split('% Proposed additions', 1)[0]
        ju = inherited.split(r'\item {\Large{沮}}', 1)[1].split('菹\t', 1)[0]
        for reading, gloss in (
            ('dziəX', 'stop'), ('tsiəH', 'in 沮洳'), ('tshiə', 'stop; wrong'),
            ('tsiə', 'in the compound surname 沮渠'), ('tṣiə', 'a surname, as in 沮誦'),
        ):
            self.assertIn(rf'\textit{{{reading}}} ‘{gloss}', ju)
        maggot = body.split('\n䏣\n', 1)[1].split('\n䢐\n', 1)[0]
        self.assertIn(r'\textit{tshiə} ‘a maggot in meat’', maggot)
        self.assertIn(r'\textit{tshiəH} ‘a fly maggot’', maggot)
        self.assertIn(r'\textit{tsiə} ‘a snake-eating arthropod in 蝍蛆’', inherited)
        zu = inherited.split('蒩\t', 1)[1].split(r'\item {\Large{沮}}', 1)[0]
        self.assertIn(r'\textit{tshiə} ‘in 苞蒩, a wrapping or bundle’', zu)
        self.assertIn(r'\textit{tsuX} ‘a thatch-grass mat’', zu)
        self.assertNotIn('苞蒩', ju)

    def test_qie_derivatives_keep_their_parent_and_lexical_reading(self):
        body = self.entry('01-57').split(r'\par ', 1)[0]
        for parent, graph in [('苴', '䃊'), ('苴', '𢯽'), ('柤', '𦳏'), ('鉏', '𪆷')]:
            with self.subTest(graph=graph):
                group = body.split(r'\item {\Large{' + parent + '}}', 1)[1]
                group = group.split(r'\item ', 1)[0].split(r'\end{itemize}', 1)[0]
                self.assertIn(f'\n{graph}\n', group)
        cha = body.split('\n查\n', 1)[1].split('\n渣\n', 1)[0]
        self.assertIn(r'\textit{dẓea} ‘in 查郎', cha)
        self.assertIn(r'\textit{dẓae} ‘floating wood', cha)
        self.assertIn(r'\textit{tṣae} ‘a river in Yiyang', body.split('\n渣\n', 1)[1])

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
        self.assertIn('Ting cites 古, 固 and 涸', entry)
        self.assertIn('\\parencite[1--2]{Ting2014VoicedFinals}', entry)
        graph = entry[entry.index('㱠'):]
        self.assertIn('\\textsuperscript{mal·}ka', graph.split(';', 1)[0])
        self.assertIn('\\textit{khu}', graph.split(';', 1)[0])

    def test_gourd_graph_has_its_own_reading_and_gloss(self):
        entry = self.entry('01-01')
        start = entry.index('\n㼋\n')
        graph = entry[start:entry.index(';', start)]
        self.assertIn('\\textsuperscript{·cucur}', graph)
        self.assertIn('\\textit{ku} ‘gourd’', graph)
        self.assertIn('㼋 immediately after 茹 at 人渚切', entry)
        self.assertIn('P.5531 with 如与反 and S.2071 with 知與反', entry)

    def test_gu_subordinate_additions_follow_their_phonetics(self):
        entry = self.entry('01-01').split('% Proposed additions', 1)[1]
        gu = entry[entry.index(r'\item {\Large{固}}'):entry.index(r'\item {\Large{胡}}')]
        hu = entry[entry.index(r'\item {\Large{胡}}'):entry.index(r'\item {\Large{辜}}')]
        for branch, graph, label, initial, reading, gloss in (
            (gu, '鯝', 'pis·', 'k', 'kuH', 'fish intestines'),
            (gu, '䍛', 'nass:', 'k', 'kuH', 'fish trap'),
            (gu, '凅', 'glac·', 'k', 'kuH', 'congeal; open'),
            (hu, '猢', 'can·', 'g', 'ḫu', 'ape-like animal (in 獑猢)'),
            (hu, '醐', 'vin·', 'g', 'ḫu', 'clarified dairy fat (in 醍醐)'),
            (hu, '箶', 'bamb:', 'g', 'ḫu', 'quiver (in 箶簏); a kind of bamboo'),
            (hu, '糊', 'oryz·', 'g', 'ḫu', 'stick; paste (v.)'),
        ):
            self.assertIn(
                f'\n{graph}\n'
                rf'{{\large{{\textsuperscript{{{label}}}{initial}\textoverset{{a}}{{a}}}}}},'
                f'\n\\textit{{{reading}}} ‘{gloss}’;\n',
                branch,
            )

    def test_hu_plant_name_display_distinguishes_the_readings(self):
        entry = self.entry('01-01')
        graph = entry[entry.index('\n葫\t'):entry.index('\n餬\t')]
        self.assertIn(
            r'\textit{ḫu} ‘bottle gourd, in 葫瓜; also a plant name’;',
            graph,
        )
        self.assertIn(r'\textit{hu} ‘garlic’;', graph)

    def test_ju_additions_follow_the_inherited_phonetic(self):
        inherited, additions = self.entry('01-01').split('% Proposed additions', 1)
        robe = inherited.split('\n裾\t', 1)[1].split('\n踞\t', 1)[0]
        self.assertIn(r'\textit{kiə} ‘skirt of a garment’', robe)
        self.assertIn(r'\textit{kiəH} ‘disrespectful, a spelling of 倨’', robe)
        branch = additions.split(r'\item {\Large{居}}', 1)[1].split(
            r'\item {\Large{辜}}', 1
        )[0]
        for graph in '䝻鶋蜛崌涺𦱅䛯䱟':
            self.assertIn(f'\n{graph}\n', branch)
        self.assertIn(
            '\n鶋\n' + r'{\large{k\textoverset{b}{a}{\textsuperscript{·av}}}},',
            branch,
        )
        self.assertIn(
            '\n䱟\n' + r'{\large{\textsuperscript{pis·}k\textoverset{b}{a}}},'
            '\n\\textit{kiə} ‘creature called 蜛蠩’;\n'
            '\\textit{kiəH} ‘a kind of fish’;\n',
            branch,
        )

    def test_fine_stone_graph_preserves_both_transmitted_readings(self):
        entry = self.entry('01-01')
        self.assertIn(
            '\n㕆\n{\\large{\\textsuperscript{caut·}ka}},\n'
            '\\textit{ḫuX} ‘fine stone’;\n\\textit{tuX} ‘fine stone’;',
            entry,
        )

    def test_gu_reading_overlays_keep_the_inherited_forms(self):
        inherited = self.entry('01-01').split('% Proposed additions', 1)[0]
        ju = re.search(r'\\item\s+\{\\Large\{居\}\}(.*?)(?=\n倨\t)', inherited, re.DOTALL)[1]
        self.assertIn(r'\textit{kiə}', ju)
        self.assertIn(r'\textit{kiəH}', ju)
        self.assertIn(r"\textit{ki} ‘an introductory particle, as in the Liji’", ju)
        ku = inherited.split(r'\item {\Large{苦}}', 1)[1].split('\n楛\t', 1)[0]
        self.assertEqual(re.findall(r'\\textit\{([^{}]+)\}', ku), ['khuX', 'kuX', 'khuH'])

    def test_gu_nested_additions_keep_the_whole_attested_phonetics(self):
        additions = self.entry('01-01').split('% Proposed additions', 1)[1]
        gu = additions.split(r'\item {\Large{辜}}', 1)[1].split(r'\item {\Large{酤}}', 1)[0]
        cover = gu.split(r'\item {\Large{嫴}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn('\n𥶜\n', cover)
        self.assertIn(r"\textit{ḫu} ‘covering (in 𥶜被)’", cover)
        wine = additions.split(r'\item {\Large{酤}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn('\n䔯\n', wine)
        self.assertIn(r"\textit{khuH} ‘sour pickles’", wine)

    def test_jiao_glosses_follow_their_readings(self):
        entry = self.entry('16-07')
        start = entry.index(r'\item {\Large{教}}')
        end = entry.index('𤉧', start)
        graph = entry[start:end]
        self.assertIn('\\textit{kaewH} ‘teach; instruct’', graph)
        self.assertIn('\\textit{kaew} ‘imitate’', graph)
        carriage = entry.index('䡈\t')
        self.assertNotIn('‘imitate’', entry[carriage:entry.index('\n訤\n', carriage)])
        source = json.loads((ROOT / 'data/entries/canonical_curation/16-07.json').read_text(encoding='utf-8'))
        decision = next(d for d in source['canonical_reading_decisions']
                        if d['id'] == 'guangyun-16-07-jiao-level')
        self.assertIn('肴 rhyme (效攝)', decision['provenance'])
        self.assertIn('\\textcite[203--204]{Jin2005ChineseCharacters}', entry)
        self.assertGreater(entry.index('Early forms of 教'), end)

    def test_yao_keeps_the_teaching_fire_graph_under_教(self):
        entry = self.entry('16-07')
        branch = entry.split(r'\item {\Large{教}}', 1)[1].split(r'\end{itemize}', 1)[0]
        fire = branch.split('\n𤉧\n', 1)[1]
        self.assertIn(r'\textsuperscript{ign·}', fire)
        self.assertIn(r"\textit{kaewX} ‘to set crossed pieces of wood alight’;", fire)
        self.assertNotIn(r'\textit{kaewH}', fire)
        self.assertIn('the departing 古到切 which the 澤存堂 witness writes 烄', entry)

    def test_carriage_body_readings_stay_with_jiao(self):
        entry = self.entry('16-06')
        start = entry.index('較\t')
        graph = entry[start:entry.index('烄\t', start)]
        self.assertIn('\\textsuperscript{vehic·}', graph)
        self.assertIn('\\textit{kaewk} ‘body of a carriage; straight; summary’', graph)
        self.assertIn('\\textit{kaewH} ‘unequal’', graph)

    def test_jiao_fire_readings_keep_both_guangyun_rhymes(self):
        entry = self.entry('16-06')
        fire = entry.split('烄\t', 1)[1].split('佼\t', 1)[0]
        self.assertIn(r"\textit{kaewX} ‘to set crossed pieces of wood alight’", fire)
        self.assertIn(r"\textit{kawH} ‘to set crossed pieces of wood alight’", fire)

    def test_jiao_distinguishes_direct_and_nested_bamboo_spellings(self):
        entry = self.entry('16-06')
        direct, branches = entry.split(r'\begin{itemize}', 1)
        rope = direct.split('\n筊\n', 1)[1].split('\n㬵\n', 1)[0]
        self.assertIn(r"\textit{ḫaew} ‘bamboo rope’", rope)
        self.assertIn(r"\textit{kaewX} ‘bamboo rope’", rope)
        shin = branches.split(r'\item {\Large{骹}}', 1)[1].split(r'\item', 1)[0]
        bamboo = shin.split('\n䉰\n', 1)[1].split('\n䕧\n', 1)[0]
        self.assertIn(r"\textit{kaew} ‘bamboo rope’", bamboo)
        self.assertIn(r"\textit{kaewX} ‘bamboo shoots’", bamboo)
        shelter = branches.split(r'\item {\Large{㝔}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn('\n𢯴\n', shelter)

    def test_jiao_keeps_the_rising_shelter_reading_on_its_attested_graph(self):
        entry = self.entry('16-06')
        yao = entry.split('\n窔\t', 1)[1].split('\n較\t', 1)[0]
        branch = entry.split(r'\item {\Large{㝔}}', 1)[1].split('\n𢯴\n', 1)[0]
        self.assertIn(r'\textit{qewH}', yao)
        self.assertNotIn(r'\textit{qewX}', yao)
        self.assertIn(r"\textit{qewX} ‘southeastern corner of a room’", branch)
        self.assertIn(r'\textit{qewH}', branch)
        self.assertNotIn(r'\textit{qew}', branch)

    def test_bo_keeps_distinct_glosses_and_the_whole_daughter_phonetic(self):
        entry = self.entry('17-15')
        head, children = entry.split(r'\begin{itemize}', 1)
        branch = children.split(r'\item {\Large{駮}}', 1)[1].split(r'\end{itemize}', 1)[0]
        daughter, projectile = branch.split('\n礮\n', 1)
        self.assertIn(r'\large{puk₄}', head)
        self.assertIn(r"\textit{paewk} ‘horse with a mottled coat’", head)
        self.assertNotIn(r'\textit{kaewk}', head)
        self.assertIn(r'\textsuperscript{equ·}', daughter)
        self.assertIn(r"\textit{paewk} ‘horse-like beast with serrated teeth", daughter)
        self.assertIn(r"\textit{kaewk} ‘mixed; horse-like beast with one horn", daughter)
        self.assertIn(r"\textit{phaewH} ‘stone projectile’", projectile)

    def test_scissors_and_colonel_glosses_are_scoped_to_jiao_series(self):
        entry = self.entry('16-06')
        start = entry.index('鉸\t')
        scissors = entry[start:entry.index('\\par The received form', start)]
        for reading in ('kaew', 'kaewX'):
            self.assertIn(rf'\textit{{{reading}}} ‘scissors’', scissors)
        self.assertIn('\\textit{kaewH} ‘scissors; to ornament with metal’', scissors)
        start = entry.index('校\t')
        school = entry[start:entry.index('狡\t', start)]
        self.assertIn('\\textit{ḫaewH} ‘commandant (in 校尉); a surname’', school)
        self.assertIn('\\textit{kaewH} ‘to check or compare’', school)
        self.assertIn('\\textit{ḫaew} ‘central stem of a ritual serving vessel’', school)
        self.assertIn('\\textit{ḫaewX} ‘leg of a low table’', school)
        self.assertIn('\\textit{kaewX} ‘swift; brushwood’', school)

    def test_jiao_hand_graph_retains_distinct_dictionary_and_inscriptional_evidence(self):
        entry = self.entry('16-06')
        start = entry.index('挍\t')
        graph = entry[start:entry.index('校\t', start)]
        self.assertIn('\\textsuperscript{man·}', graph)
        self.assertIn('\\textit{kaew} ‘disorder; resentment’', graph)
        self.assertIn('\\textit{kaewX} ‘disorder; resentment’', graph)
        self.assertIn('\\textit{kaewH} ‘to requite; to check or compare’', graph)
        self.assertIn('歐佳 reads 挍 on the Cao Wei tomb tags', entry)

    def test_jiao_person_graph_and_xiao_subgroup_keep_readings_separate(self):
        entry = self.entry('16-06')
        start = entry.index('佼\t')
        graph = entry[start:entry.index('姣\t', start)]
        self.assertIn('\\textit{kaewX} ‘beautiful (also written 姣)', graph)
        self.assertIn('\\textit{kaew} ‘to join or mingle’', graph)
        self.assertIn('\\textit{ḫaewX} ‘clever among ordinary people; to join’', graph)

        parent = entry.index('\\item {\\Large{效}}')
        child = entry.index('傚\t', parent)
        end = entry.index('\\end{itemize}', child)
        self.assertIn('\\textit{ḫaewX} ‘to become manifest (of a matter)’', entry[parent:child])
        self.assertIn('\\textit{ḫaewH} ‘to instruct; to follow as a model’', entry[child:end])
        self.assertNotIn('\\textit{ḫaewX}', entry[child:end])
        variant = entry.index('効\t')
        self.assertIn('\\textit{ḫaewH} ‘variant of 效’', entry[variant:entry.index('晈\t', variant)])
        self.assertIn('Zhu Guofan argues for Wang', entry)

    def test_jiao_additions_keep_components_and_readings_with_their_graphs(self):
        entry = self.entry('16-06')
        travel, bird, vessel, carriage, subgroup = (
            entry.index(marker)
            for marker in ('\n䢒\n', '\n鵁\n', '\n䍊\n', '\n轇\n', '\\begin{itemize}')
        )
        self.assertIn('\\textsuperscript{amb·}', entry[travel:bird])
        self.assertIn('\\textit{kaew} ‘to meet or come together’', entry[travel:bird])
        self.assertIn('\\textsuperscript{·av}', entry[bird:vessel])
        self.assertIn('\\textit{kaew} ‘bird called 鵁鶄’', entry[bird:vessel])
        self.assertIn('\\textit{haew} ‘bird resembling a wild duck', entry[bird:vessel])
        self.assertIn('\\textsuperscript{cad·}', entry[vessel:carriage])
        self.assertIn('\\textit{kaew} ‘clay musical instrument', entry[vessel:carriage])
        self.assertIn('\\textit{kaewk} ‘name of a vessel or instrument’', entry[vessel:carriage])
        self.assertIn('\\textit{khek} ‘wind instrument’', entry[vessel:carriage])
        self.assertIn('\\textit{kek} ‘wind instrument’', entry[vessel:carriage])
        self.assertIn('\\textsuperscript{vehic·}', entry[carriage:subgroup])
        self.assertIn('\\textit{kaew} ‘in 轇轕', entry[carriage:subgroup])
        self.assertIn('𪁉, with 鳥 on the left', entry)

    def test_jiao_distinguishes_yao_graphs_and_xiao_readings(self):
        entry = self.entry('16-06')
        mouth = entry[entry.index('咬\t'):entry.index('挍\t')]
        tooth = entry[entry.index('\n齩\n'):entry.index('\n詨\n')]
        speech = entry[entry.index('\n詨\n'):entry.index('\\begin{itemize}')]
        self.assertIn('\\textsuperscript{or·}', mouth)
        self.assertIn('\\textit{kaew} ‘bird call’', mouth)
        self.assertIn('\\textit{kaewX} ‘a sound, as in the Zhuangzi’', mouth)
        self.assertIn('\\textit{ṅaewX} ‘to gnaw a bone’', mouth)
        self.assertIn('\\textsuperscript{dent·}', tooth)
        self.assertIn('\\textit{ṅaewX} ‘to gnaw a bone’', tooth)
        self.assertIn('\\textit{ḫaewX} ‘to gnaw a bone’', tooth)
        self.assertNotIn('bird call', tooth)
        self.assertIn('\\textsuperscript{dic·}', speech)
        self.assertIn('\\textit{kaew} ‘to boast’', speech)
        self.assertIn('\\textit{ḫaewH} ‘to shout’', speech)
        self.assertIn('\\textit{haewH} ‘to howl loudly’', speech)
        self.assertIn('\\textit{kaewH} ‘to call out’', speech)
        self.assertIn('\\textit{haew} ‘to call out (in Wu usage)’', speech)

    def test_jiao_jiaos_distinguish_initials_tones_and_glosses(self):
        entry = self.entry('16-06')
        woman = entry[entry.index('姣\t'):entry.index('咬\t')]
        plant_start = entry.index('茭\t')
        plant = entry[plant_start:entry.index('蛟\t', plant_start)]
        self.assertNotIn('\\textit{haew}', woman)
        self.assertIn('\\textit{ḫaew} ‘licentious’', woman)
        self.assertIn('\\textit{kaewX} ‘beautiful or alluring’', woman)
        self.assertIn('\\textit{ḫaewH} ‘licentious’', woman)
        self.assertIn('\\textit{kaewX} ‘lotus root (a Jiangdong usage)’', plant)
        self.assertIn('\\textit{ḫaewX} ‘water caltrop rhizome (in 茭䒝)’', plant)
        self.assertIn('\\textit{khaewH} ‘to deceive (in 茭媞)’', plant)

    def test_xiao_under_yao_has_its_own_reading(self):
        entry = self.entry('16-07')
        parent = entry.index('{肴}')
        child = entry.index('淆', parent)
        group_end = entry.index('\\end{itemize}', parent)
        self.assertLess(child, group_end)
        graph = entry[child:entry.index(';', child)]
        self.assertIn('\\textsuperscript{aq·}', graph)
        self.assertIn('\\textit{ḫaew} ‘turbid water (in 混淆)’', graph)
        variant = entry.index('餚', parent)
        self.assertLess(variant, group_end)
        variant_entry = entry[variant:entry.index(';', variant)]
        self.assertIn('\\textsuperscript{ed·}', variant_entry)
        self.assertIn('\\textit{ḫaew} ‘variant of 肴’', variant_entry)
        self.assertIn('殽 with 肴 as phonetic', entry)

    def test_yao_readings_distinguish_the_departing_variants(self):
        entry = self.entry('16-07')
        head = entry[:entry.index('\n㤊\n')]
        self.assertIn('\\textit{ḫaew} ‘line of a hexagram’', head)
        self.assertIn('\\textit{ḫaewH} ‘variant of 效’', head)
        parent = entry.index('{肴}')
        mixed = entry.index(r'\item {\Large{殽}}', parent)
        self.assertIn('\\textit{ḫaew} ‘prepared food other than grain; pickled vegetables’',
                      entry[parent:mixed])
        mixed_entry = entry[mixed:entry.index('\n𦺔\n', mixed)]
        self.assertIn('\\textit{ḫaew} ‘to mix; to blend; disorder;', mixed_entry)
        self.assertIn('\\textit{ḫaewH} ‘variant of 效’', mixed_entry)

    def test_yao_keeps_the_two_grass_spellings_at_distinct_levels(self):
        entry = self.entry('16-07')
        direct, nested = entry.split(r'\item {\Large{肴}}', 1)
        _, mixed = nested.split(r'\item {\Large{殽}}', 1)
        self.assertIn(r"\textit{ḫaew} ‘variant of 𦺔, a yellow grass", direct.split('\n䒝\n', 1)[1])
        self.assertIn(r"\textit{ḫaew} ‘the root of a kind of grass’;", mixed.split('\n𦺔\n', 1)[1])
        teaching = direct.split('\n𡥈\n', 1)[1].splitlines()
        self.assertIn(r'\textsuperscript{·fili}', teaching[0])
        self.assertEqual(teaching[1:3], [
            r"\textit{kaew} ‘to imitate’;",
            r"\textit{kaewH} ‘to imitate’;",
        ])

    def test_yao_distinguishes_direct_members_from_the_肴_subgroup(self):
        entry = self.entry('16-07')
        parent = entry.index('{肴}')
        pleased = entry.index('\n㤊\n')
        stone = entry.index('\n䂚\n')
        old_teaching_form = entry.index('\n𢼂\t')
        self.assertLess(pleased, stone)
        self.assertLess(stone, old_teaching_form)
        self.assertLess(old_teaching_form, parent)
        self.assertIn('\\textsuperscript{cor·}', entry[pleased:stone])
        self.assertIn('\\textit{ḫaew} ‘pleased; gratified’', entry[pleased:stone])
        self.assertIn('\\textit{ḫaewH} ‘pleased; gratified’', entry[pleased:stone])
        self.assertIn('\\textsuperscript{lap·}', entry[stone:old_teaching_form])
        self.assertIn('\\textit{ḫaew} ‘name of a kind of stone’',
                      entry[stone:old_teaching_form])
        gardenia = entry.index('\n㮁\n', parent)
        group_end = entry.index('\\end{itemize}', parent)
        self.assertLess(gardenia, group_end)
        self.assertIn('\\textsuperscript{arb·}', entry[gardenia:group_end])
        self.assertIn('\\textit{ḫaew} ‘gardenia (in 㮁桃)’', entry[gardenia:group_end])
        jiao = self.entry('16-06')
        variant = re.search(r'^恔\t(.*?)(?=^効\t)',
                            jiao, re.MULTILINE | re.DOTALL)
        self.assertIsNotNone(variant)
        self.assertIn('\\textit{ḫaewH} ‘pleased; gratified’', variant[1])

    def test_yao_keeps_both_guangyun_readings_of_human_member_under_肴(self):
        entry = self.entry('16-07')
        parent = entry.index('{肴}')
        group_end = entry.index('\\end{itemize}', parent)
        member = entry.index('\n倄\n', parent, group_end)
        next_member = entry.index('\n誵\n', member, group_end)
        graph = entry[member:next_member]
        self.assertIn('\\textsuperscript{hom·}', graph)
        self.assertIn('\\textit{ḫaew} ‘cry of pain; to prick’', graph)
        self.assertIn('\\textit{ḫwəyX} ‘to cry out in pain’', graph)
        self.assertEqual(graph.count('\\textit{ḫaew}'), 1)
        self.assertIn('何交切 and 于包切, both transcribed ḫaew', entry)
        self.assertIn('\\textcite[359]{Long1965ExceptionalFanqie}', entry)

    def test_yao_and_jiao_variants_keep_their_graphic_placements(self):
        entry = self.entry('16-07')
        parent = entry.index('{肴}')
        group_end = entry.index('\\end{itemize}', parent)
        speech = entry.index('\n訤\n', 0, parent)
        beam = entry.index('\n𣏠\n', speech, parent)
        bird = entry.index('\n𩾾\n', beam, parent)
        bag = entry.index('\n𩎔\n', bird, parent)
        self.assertIn('\\textit{ṇae} ‘in an awkward predicament', entry[speech:beam])
        self.assertIn('\\textit{ḫaew} ‘rafter’', entry[beam:bird])
        self.assertIn('\\textsuperscript{·av}', entry[bird:bag])
        self.assertIn('\\textit{haew} ‘ducklike waterbird', entry[bird:bag])
        self.assertIn('\\textit{kaew} ‘bird called 鵁鶄’', entry[bird:bag])
        self.assertIn('\\textit{kaew} ‘bag’', entry[bag:parent])
        nested_speech = entry.index('\n誵\n', parent, group_end)
        self.assertIn('\\textit{ḫaew} ‘speak irreverently’',
                      entry[nested_speech:group_end])
        self.assertIn('as the spelling with 爻 of 𩎦 (16-06)', entry)
        jiao = self.entry('16-06')
        other_bag = jiao.index('\n𩎦\n')
        graph = jiao[other_bag:jiao.index('\\begin{itemize}', other_bag)]
        self.assertIn('\\textsuperscript{alut·}', graph)
        self.assertIn('\\textit{kaew} ‘bag’', graph)
        self.assertIn('\\textit{ḫaew} ‘bag’', graph)

    def test_jiao_keeps_the_three_witnessed_readings_of_洨(self):
        entry = self.entry('16-06')
        member = entry.index('\n洨\n')
        self.assertLess(member, entry.index('\\begin{itemize}'))
        graph = entry[member:].split('\\item', 1)[0]
        self.assertIn('\\textsuperscript{aq·}', graph)
        self.assertIn('\\textit{ḫaew} ‘river in Changshan; county in Pei’', graph)
        self.assertIn('\\textit{kaew} ‘Han settlement in Pei’', graph)
        self.assertIn('\\textit{ḫaewH} ‘river in Changshan’', graph)

    def test_jie_readings_follow_the_graphs_in_the_nested_he_branch(self):
        entry = self.entry('35-21')
        self.assertNotIn('\\gsctarget{35-01}', self.book)
        member = entry.index('\\item {\\Large{盍}}')
        branch = entry[member:entry.index('\\item {\\Large{劫}}', member)]
        for start, end, readings in [
            ('嗑', '\n榼\t', {'haep': 'sound of laughter', 'kap': 'talkative',
                        'ḫap': 'in the hexagram name 噬嗑'}),
            ('溘', '\n磕\t', {'khap': 'suddenly',
                        'khayH': 'of a boat, to run aground on sand'}),
            ('磕', '\n饁\t', {'khayH': 'sound of stone in 硠磕', 'khap': 'sound of stone',
                        'khat': 'sound of stone', 'ḫap': 'sound of stone'}),
        ]:
            with self.subTest(graph=start):
                graph = branch.split(f'\n{start}\t', 1)[1].split(end, 1)[0]
                for reading, gloss in readings.items():
                    self.assertIn(f'\\textit{{{reading}}} ‘{gloss}’', graph)
        cover = entry.split(r'\item {\Large{蓋}}', 1)[1].split('\n壒\n', 1)[0]
        self.assertIn(r'\textit{ḫap} ‘mat used as a cover’', cover)
        self.assertIn(r'\textit{kap} ‘surname’', cover)
        self.assertIn(r'\textit{kayH} ‘a cover; to cover; sentence opener’', cover)
        self.assertIn('\\textit{ḫap} ‘to cover; why not?’',
                      entry.split('\\item {\\Large{盇}}', 1)[1].split('\n葢\t', 1)[0])

    def test_published_he_members_keep_their_readings_under_he(self):
        entry = self.entry('35-21')
        start = entry.index('\\item {\\Large{盍}}')
        branch = entry[start:entry.index('\\item {\\Large{劫}}', start)]
        for character, following, semantic, readings in (
            ('篕', '熆', r'\textsuperscript{bamb:}kap',
             {'ḫap': 'coarse mat', 'kayH': 'coarse mat'}),
            ('熆', '𨜴', r'\textsuperscript{ign·}kap', {'ḫap': 'to blow on a fire'}),
            ('𨜴', '瞌', r'kap\textsuperscript{·urb}',
             {'ḫap': 'place name', 'kap': 'place name', 'khayH': 'place name'}),
            ('瞌', '𧪞', r'\textsuperscript{ocul·}kap',
             {'khap': 'sleepy'}),
        ):
            with self.subTest(graph=character):
                graph = branch.split(f'\n{character}\n', 1)[1].split(f'\n{following}\n', 1)[0]
                self.assertIn(semantic, graph)
                self.assertEqual(re.findall(r'\\textit\{([^}]+)}', graph), list(readings))
                for reading, gloss in readings.items():
                    self.assertIn(f'\\textit{{{reading}}} ‘{gloss}’', graph)

    def test_qu_door_graph_keeps_its_readings_under_jie(self):
        entry = self.entry('35-21')
        direct = entry.split(r'\item {\Large{盍}}', 1)[0]
        graph = direct.split('\n㧁\n', 1)[1].split('\n砝\n', 1)[0]
        self.assertIn(r'\textsuperscript{ost·}k\textoverset{b}{a}p', graph)
        readings = {
            'kəp': 'to close a door',
            'khəp': 'sound of a door shutting',
            'ḫap': 'to close a door; surname',
            'khiəH': 'to close a door',
        }
        self.assertEqual(re.findall(r'\\textit\{([^}]+)}', graph), list(readings))
        for reading, gloss in readings.items():
            self.assertIn(f'\\textit{{{reading}}} ‘{gloss}’', graph)

    def test_yao_readings_and_carriage_fitting_gloss(self):
        entry = self.entry('16-07')
        parent = entry.index('{肴}')
        mountain = entry.index('\n崤\n', parent)
        group_end = entry.index('\\end{itemize}', parent)
        self.assertLess(mountain, group_end)
        settlement = entry.index('\n郩\n', mountain)
        self.assertLess(settlement, group_end)
        graph = entry[mountain:settlement]
        self.assertIn('\\textsuperscript{mon·}', graph)
        self.assertIn('\\textit{ḫaew} ‘Xiao, a mountain in Hongnong’', graph)
        self.assertIn('\\textit{ḫaw} ‘Xiao, a mountain in Hongnong’', graph)
        graph = entry[settlement:group_end]
        self.assertIn('\\textsuperscript{·urb}', graph)
        self.assertIn('\\textit{ḫaew} ‘Xiao, a mountain in Hongnong (also 崤 and 殽)’', graph)
        self.assertIn('\\textit{qawX} ‘name of a settlement’', graph)
        carriage = entry.index('䡈\t')
        graph = entry[carriage:entry.index(';', carriage)]
        self.assertIn('\\textit{kaewk} ‘curved fitting on a carriage side rail’', graph)
        fitting = entry[carriage:entry.index('\n訤\n', carriage)]
        self.assertIn(r"\textit{kaewH} ‘straight; unequal, also written 較’;", fitting)

    def test_jiao_jiyun_readings_stay_with_their_graphs(self):
        entry = self.entry('16-06')
        for character, following, readings in (
            ('佼', '姣', {
                'ḫaew': 'to imitate; to resemble',
                'ḫaewH': 'clever among ordinary people',
                'kaewH': 'to join or mingle',
            }),
            ('轇', '齩', {'ḫaewX': 'many carriages (in 轇輵)'}),
        ):
            graph = re.search(
                rf'^{character}[\t\n](.*?)(?=^{following}[\t\n])',
                entry, re.MULTILINE | re.DOTALL,
            )
            self.assertIsNotNone(graph, character)
            for form, gloss in readings.items():
                self.assertIn(f'\\textit{{{form}}} ‘{gloss}’', graph[1])

    def test_zhong_readings_stay_with_their_graphs(self):
        entry = self.entry('12-08')
        for character, next_character, readings in (
            ('踵', '衝', ('ciəwṅX', 'ṭhiəwṅH')),
            ('瞳', '曈', ('duwṅ',)),
            ('曈', '潼', ('duwṅ', 'thuwṅX', 'thuwṅ')),
            ('潼', '穜', ('duwṅ', 'chiəwṅ')),
            ('穜', '𣦟', ('ḍiəwṅ', 'duwṅ')),
        ):
            match = re.search(
                rf'^({character}[\t\n].*?)(?=^{next_character}[\t\n])',
                entry, re.MULTILINE | re.DOTALL,
            )
            self.assertIsNotNone(match, character)
            displayed = re.findall(r'\\textit\{([^{}]+)\}', match[1])
            self.assertEqual(list(dict.fromkeys(displayed)), list(readings), character)
        self.assertIn('\\textit{duwṅ} ‘pupil of the eye’', entry)
        self.assertIn('\\textit{ṭhiəwṅH} ‘walk unsteadily, in 躘踵’', entry)
        branch = entry[entry.index(r'\item {\Large{童}}'):]
        branch = branch[:branch.index(r'\end{itemize}')]
        self.assertIn('\n曈\n{\\large{\\textsuperscript{sol·}toṅ}},', branch)
        self.assertIn('\n潼\n{\\large{\\textsuperscript{aq·}toṅ}},', branch)

    def test_zhong_vessel_and_bell_follow_their_received_phonetics(self):
        entry = self.entry('12-08')
        _, tong = entry.split(r'\item {\Large{童}}', 1)
        tong = tong.split(r'\end{itemize}', 1)[0]
        vessel_branch = entry.split(r'\item {\Large{鍾}}', 1)[1].split(r'\item', 1)[0]
        vessel, bamboo = vessel_branch.split('\n籦\n', 1)
        bell = tong[tong.index('\n鐘\t'):tong.index('\n䡴\n')]
        for node in (vessel, bell):
            self.assertIn(r'\textsuperscript{met·}toṅ', node)
        self.assertIn(r'\textit{ciəwṅ} ‘wine vessel; a measure of capacity; surname’', vessel)
        self.assertIn(r'\textit{ciəwṅH} ‘wine vessel; bell (musical instrument)’', vessel)
        self.assertIn(r'\textit{ciəwṅ} ‘a bamboo used for flutes (in 籠籦)’', bamboo)
        self.assertIn(r'\textit{ciəwṅ} ‘bell (musical instrument)’', bell)
        self.assertNotIn(r'\textit{ciəwṅH}', bell)
        self.assertIn(r'\textit{duwṅ} ‘child, one who has not established a household; surname’', tong[:tong.index('\n𠟍\t')])
        servant = tong[tong.index('\n僮\t'):tong.index('\n瞳\t')]
        self.assertIn(r'\textit{duwṅ} ‘servant; obstinate; foolish; surname’', servant)

    def test_tong_vehicle_and_boat_readings_stay_with_their_graphs(self):
        tong = self.entry('12-08').split(r'\item {\Large{童}}', 1)[1]
        tong = tong.split(r'\end{itemize}', 1)[0]
        carriage = tong.split('\n幢\t', 1)[1].split('\n撞\t', 1)[0]
        strike = tong.split('\n撞\t', 1)[1].split('\n僮\t', 1)[0]
        vehicle, boat = tong.split('\n䡴\n', 1)[1].split('\n艟\n', 1)
        self.assertIn(r'\textit{ḍaewṅ} ‘banner; standard’', carriage)
        self.assertIn(r'\textit{ḍaewṅH} ‘canopy on an imperial consort’s carriage’', carriage)
        self.assertIn(r'\textit{ḍaewṅH} ‘strike a bell’', strike)
        self.assertIn(r'\textsuperscript{vehic·}toṅ', vehicle)
        self.assertIn(r'\textit{chiəwṅ} ‘war chariot for breaking enemy ranks’', vehicle)
        self.assertIn(r'\textit{ḍaewṅH} ‘siege vehicle for attacking city walls’', vehicle)
        self.assertIn(r'\textsuperscript{nav·}toṅ', boat)
        self.assertIn(r'\textit{chiəwṅ} ‘warship, in 艟艨 or 艨艟’', boat)
        self.assertIn(r'\textit{ḍaewṅH} ‘a kind of short boat’', boat)
        self.assertIn(r'\textit{duwṅ} ‘warship, in 艨艟’', boat)

    def test_zhong_and_tong_keep_their_nested_heart_graphs_separate(self):
        entry = self.entry('12-08')
        chong = entry.split(r'\item {\Large{憧}}', 1)[1].split(r'\item', 1)[0]
        zhong = entry.split(r'\item {\Large{㣫}}', 1)[1].split(r'\end{itemize}', 1)[0]
        self.assertIn('\n𢤤\n', chong)
        self.assertIn(r"\textit{ḍaewṅH} ‘fierce and obstinate, a variant of 憧’", chong)
        self.assertIn('\n𢡹\n', zhong)
        self.assertIn(r"\textit{jiəwṅX} ‘sense uncertain; glossed 自要 in the Guangyun’", zhong)

    def test_tong_and_zhong_variant_spellings_stay_in_their_branches(self):
        direct, tong = self.entry('12-08').split(r'\item {\Large{童}}', 1)
        tong = tong.split(r'\end{itemize}', 1)[0]
        for branch, character, following, semantic, gloss in (
            (direct, '踵', '衝', 'ped·', r'\textit{ciəwṅX} ‘heel; foot; follow;'),
            (direct, '尰', '𨔝', 'claud·', r'\textit{jiəwṅX} ‘swelling of the feet’'),
            (tong, '𤺄', '幢', 'infirm·', r'\textit{jiəwṅX} ‘swelling of the feet’'),
            (tong, '𣦟', '鐘', 'cess·', r'\textit{ciəwṅX} ‘heel (variant also written 歱 and 踵)’'),
        ):
            node = branch.split(f'\n{character}\t', 1)[1].split(f'\n{following}\t', 1)[0]
            self.assertIn(rf'\textsuperscript{{{semantic}}}toṅ', node)
            self.assertIn(gloss, node)
        net = tong.split('\n罿\t', 1)[1].split('\n𤺄\t', 1)[0]
        self.assertIn(r'\textit{duwṅ} ‘net set on a carriage for trapping birds’', net)
        self.assertIn(r'\textit{chiəwṅ} ‘bird-trapping net’', net)

    def test_dong_readings_and_received_graphic_branches(self):
        entry = self.entry('12-08')
        direct = entry.split(r'\item {\Large{童}}', 1)[0]
        variant = direct.split('\n𨔝\n', 1)[1]
        self.assertIn(r'\textsuperscript{amb·}toṅ', variant)
        self.assertIn(r'\textit{duwṅX} ‘move (old spelling of 動)’', variant)
        dong = entry.split(r'\item {\Large{動}}', 1)[1].split(r'\end{itemize}', 1)[0]
        head, derivatives = dong.split('\n慟\t', 1)
        grief, singing = derivatives.split('\n㗢\n', 1)
        self.assertIn(r'\textit{duwṅX} ‘be restless; go out; rise; shake’', head)
        self.assertIn(r'\textit{duwṅH} ‘weep bitterly, grieve deeply’', grief)
        self.assertIn(r'\textsuperscript{or·}t\textoverset{a}{o}ṅ', singing)
        self.assertIn(r'\textit{həwṅ} ‘sing’', singing)
        self.assertIn(r'\textit{duwṅH} ‘sound of loud singing’', singing)
        self.assertIn(r'\textit{həwṅH} ‘loud sound’', singing)

    def test_dong_and_tong_plant_graphs_have_distinct_placements(self):
        _, after_tong = self.entry('12-08').split(r'\item {\Large{童}}', 1)
        tong, dong = after_tong.split(r'\item {\Large{董}}', 1)
        supervisor = dong.split('\n懂\n', 1)[0]
        self.assertIn(r'\textit{tuwṅX} ‘supervise, direct, set right; make firm; surname’', supervisor)
        self.assertIn(r'\textit{ciəwṅX} ‘short-haired, in 董董’', supervisor)
        plant = tong.split(r'\item {\Large{蕫}}', 1)[1].split('\n𢤦\n', 1)[0]
        self.assertIn(r'\textsuperscript{herb˸}toṅ', plant)
        self.assertIn(r'\textit{duwṅ} ‘a plant name’', plant)
        self.assertIn(r'\textit{tuwṅX} ‘a cattail-like plant, in 薡蕫; lotus root’', plant)

    def test_dong_variant_spellings_are_nested_under_their_received_components(self):
        begin = r'\begin{itemize}[noitemsep]'
        end = r'\end{itemize}'
        direct, after_tong = self.entry('12-08').split(r'\item {\Large{童}}', 1)
        tong, children = after_tong.split(begin, 1)
        plant = children.split(r'\item {\Large{蕫}}', 1)[1].split(end, 1)[0]
        dong = after_tong.split(r'\item {\Large{董}}', 1)[1].split(r'\item {\Large{動}}', 1)[0]
        for branch, graph, label, gloss in (
            (direct, '箽', 'bamb˸', 'bamboo utensil; surname'),
            (tong, '𥳘', 'bamb˸', 'bamboo utensil; a kind of bamboo'),
            (plant, '𢤦', 'cor·', 'bewildered, in 懵𢤦'),
            (dong, '懂', 'cor·', 'bewildered, in 懵懂'),
        ):
            expected = '\n'.join((
                graph, rf'{{\large{{\textsuperscript{{{label}}}toṅ}}}},',
                rf'\textit{{tuwṅX}} ‘{gloss}’;'
            ))
            self.assertIn(expected, branch)

    def test_zhong_derivatives_keep_their_reading_specific_glosses(self):
        direct, tong = self.entry('12-08').split(r'\item {\Large{童}}', 1)
        for branch, graph, following, readings in (
            (direct, '偅', '湩', (('ciəwṅH', 'down on one’s luck, in 儱偅'),)),
            (direct, '湩', '種', (
                ('ṭiəwṅH', 'milk'), ('tuwṅH', 'milk'), ('təwṅX', 'very turbid'),
                ('duwṅ', 'carriage curtain, in 湩容'), ('ṭiəwṅX', 'turbid water'),
                ('təwṅH', 'milk'),
            )),
            (direct, '種', '腫', (('ciəwṅX', 'kind; category'), ('ciəwṅH', 'sow; plant'))),
            (direct, '腫', '踵', (('ciəwṅX', 'swelling; abscess'),)),
            (direct, '衝', '尰', (
                ('chiəwṅ', 'face; head toward; charge; thoroughfare'),
                ('chiəwṅX', 'intermingle, in 衝蓯'),
            )),
            (tong, '𠟍', '罿', (('chiəwṅ', 'prick; stab'),)),
            (tong, '𤺄', '幢', (
                ('jiəwṅX', 'swelling of the feet'), ('duwṅ', 'ulceration of a wound'),
            )),
        ):
            node = branch.split(f'\n{graph}\t', 1)[1].split(f'\n{following}\t', 1)[0]
            for reading, gloss in readings:
                self.assertIn(rf'\textit{{{reading}}} ‘{gloss}’', node)

    def test_zhong_and_tong_variant_spellings_follow_their_phonetics(self):
        direct, tong = self.entry('12-08').split(r'\item {\Large{童}}', 1)
        self.assertIn('\n'.join((
            '𠝤', r'{\large{toṅ\textsuperscript{·cult}}},',
            r'\textit{chiəwṅ} ‘prick; stab’;',
        )), direct)
        tong = tong.split(r'\item {\Large{蕫}}', 1)[0]
        self.assertIn('\n'.join((
            '𧘂', r'{\large{\textsuperscript{eo·}toṅ}},',
            r'\textit{chiəwṅ} ‘face, head toward, charge, or thoroughfare’;',
            r'\textit{chiəwṅX} ‘interlocking, in 衝蓯’;',
            r'\textit{chiəwṅH} ‘important, strategic’;',
        )), tong)

    def test_zhong_and_tong_additions_keep_their_readings_and_components(self):
        direct, tong = self.entry('12-08').split(r'\item {\Large{童}}', 1)
        tong = tong.split(r'\item {\Large{蕫}}', 1)[0]
        for branch, graph, transliteration, readings in (
            (direct, '緟', r'\textsuperscript{ser·}toṅ', (
                ('ḍiəwṅ', 'increase; add to'), ('ḍiəwṅH', 'silk thread'),
            )),
            (direct, '蝩', r'\textsuperscript{serp·}toṅ', (
                ('ḍiəwṅ', 'late-hatching silkworm'), ('ciəwṅ', 'locust'),
            )),
            (direct, '喠', r'\textsuperscript{or·}toṅ', (
                ('ciəwṅX', 'unable to speak; nauseated, in 喠𠹍'),
                ('chiəwṅX', 'panting; nauseated, in 喠𠹍'),
                ('jiəwṅX', 'nauseated, in 喠𠹍'),
                ('tshiəwṅX', 'nauseated, in 喠𠹍'),
            )),
            (direct, '瘇', r'\textsuperscript{infirm·}toṅ', (
                ('jiəwṅX', 'swelling of the feet'),
            )),
            (direct, '䱰', r'\textsuperscript{pis·}toṅ', (('ḍiəwṅX', 'a kind of fish'),)),
            (direct, '㡖', r'\textsuperscript{lint·}toṅ', (
                ('ḍiəwṅX', 'a covering, identified as 𢄐'),
            )),
            (direct, '隀', r'\textsuperscript{tum·}toṅ', (('ḍiəwṅ', 'a place name'),)),
            (direct, '𥍽', r'\textsuperscript{iacul·}toṅ', (
                ('chiəwṅ', 'short spear'),
            )),
            (direct, '褈', r'\textsuperscript{vest·}toṅ', (
                ('ḍiəwṅ', 'double; layered'), ('chiəwṅ', 'garment, in 褈褣'),
                ('ḍiəwṅH', 'silk thread'), ('jiəwṅ', 'a loose robe, in 褈褣'),
            )),
            (tong, '㼿', r'toṅ\textsuperscript{·teg}', (
                ('duwṅ', 'well-lining brick; well lining'), ('ciəwṅH', 'a kind of earthen jar'),
            )),
            (tong, '橦', r'\textsuperscript{arb·}toṅ', (
                ('duwṅ', 'tree whose flowers can be made into cloth'),
                ('ciəwṅ', 'section of timber'), ('ḍaewṅ', 'tent pole; a tree name'),
            )),
            (tong, '𧑆', r'\textsuperscript{serp·}toṅ', (('ciəwṅ', 'locust'),)),
            (tong, '𦏆', r'\textsuperscript{ov·}toṅ', (('duwṅ', 'hornless sheep'),)),
            (tong, '𩍅', r'\textsuperscript{cori·}toṅ', (('duwṅ', 'ornament on carriage fittings'),)),
            (tong, '𩻡', r'\textsuperscript{pis·}toṅ', (('duwṅ', 'a kind of fish'),)),
            (tong, '燑', r'\textsuperscript{ign·}toṅ', (('duwṅ', 'burn'),)),
            (tong, '䝑', r'\textsuperscript{porc·}toṅ', (
                ('ṭhiəwṅ', 'underground earth spirit resembling a piglet'),
            )),
            (tong, '𩪘', r'\textsuperscript{oss·}toṅ', (
                ('ḍaewṅ', 'coccyx, in 𩪘𩩝'),
            )),
            (tong, '𦔛', r'\textsuperscript{aratr·}toṅ', (
                ('ḍaewṅ', 'put seed into the ground'),
            )),
            (tong, '䆹', r'\textsuperscript{cav·}toṅ', (
                ('chiəwṅ', 'empty'), ('thuwṅX', 'dark, in 䆹竉'),
            )),
            (tong, '蹱', r'\textsuperscript{ped·}toṅ', (
                ('ciəwṅ', 'walk without making headway; walk like a small child, in 躘蹱'),
                ('ṭhiəwṅ', 'walk like a small child, in 躘蹱'),
                ('ṭhiəwṅH', 'walk unsteadily; be unable to walk, in 躘蹱'),
            )),
            (tong, '徸', r'\textsuperscript{amb·}toṅ', (
                ('ciəwṅ', 'walk without making headway; walk like a small child, in 躘徸'),
                ('chiəwṅ', 'manner of walking'),
            )),
            (tong, '𨝯', r'toṅ\textsuperscript{·urb}', (
                ('duwṅ', 'a place name; a surname'),
            )),
            (tong, '𧝎', r'\textsuperscript{vest·}toṅ', (
                ('chiəwṅ', 'a loose robe, in 𧝎褣'), ('jiəwṅ', 'a loose robe, in 𧝎褣'),
                ('ḍiəwṅ', 'increase; thick'), ('ḍaewṅ', 'a garment'),
            )),
            (tong, '䚒', r'toṅ\textsuperscript{·vid}', (('ḍaewṅ', 'see indistinctly'),)),
            (tong, '䃥', r'\textsuperscript{lap·}toṅ', (('ḍaewṅ', 'appearance of stone'),)),
            (tong, '䭚', r'\textsuperscript{ed·}toṅ', (('ḍaewṅ', 'eat without restraint'),)),
        ):
            expected = '\n'.join((
                graph, rf'{{\large{{{transliteration}}}}},',
                *(rf'\textit{{{reading}}} ‘{gloss}’;' for reading, gloss in readings),
            ))
            with self.subTest(graph=graph):
                self.assertIn(expected, branch)
                self.assertNotIn(expected, tong if branch == direct else direct)

        servant = tong.split('僮\t%tong2', 1)[1].split('瞳\t%tong1', 1)[0]
        self.assertIn(r'\textit{ṭhiəwṅH} ‘walk unsteadily, in 躘僮’;', servant)

    def test_dong_descendants_keep_their_readings_and_components(self):
        body = self.entry('12-08')
        dong = body.split(r'\item {\Large{董}}', 1)[1]
        dong = dong.split(r'\item {\Large{動}}', 1)[0]
        for graph, label, gloss in (
            ('𧄓', 'tympan', 'sound of a drum, in 𧄓𧄓'),
            ('𣿅', 'aq', 'sound of something falling into water'),
            ('𦡂', 'carn', 'fat'),
            ('嬞', 'fem', 'a woman’s given name'),
        ):
            expected = '\n'.join((
                graph, rf'{{\large{{\textsuperscript{{{label}·}}toṅ}}}},',
                rf'\textit{{tuwṅX}} ‘{gloss}’;',
            ))
            with self.subTest(graph=graph):
                self.assertIn(expected, dong)
                self.assertEqual(body.count(expected), 1)

    def test_ji_cluster_keeps_graphs_readings_and_components(self):
        body, commentary = self.entry('29-05').split(r'\par The', 1)
        self.assertIn('\n'.join((
            r'\paragraph{\textoversetlarge{29-05}{\huge{季}}}',
            r'{\large{kuit}},',
            r"\textit{kiwiyH} ‘youngest; surname’;",
        )), body)
        for graph, marker, component, reading, gloss in (
            ('悸', '\t', 'cor', 'giwiyH', 'heart palpitates'),
            ('痵', '\n', 'infirm', 'giwiyH', 'panic during illness; disordered vital breath'),
            ('㳵', '\n', 'aq', 'kiwiyH', 'name of a river'),
            ('㻑', '\n', 'gem', 'kiwiyH', 'a kind of jade'),
        ):
            with self.subTest(graph=graph):
                entry = body.split(f'\n{graph}{marker}', 1)[1]
                if marker == '\t':
                    entry = entry.split('\n', 1)[1]
                self.assertTrue(entry.startswith('\n'.join((
                    rf'{{\large{{\textsuperscript{{{component}·}}kuit}}}},',
                    rf'\textit{{{reading}}} ‘{gloss}’;',
                ))))
        self.assertTrue(body.endswith('\n'.join((
            '', '鯚', r'{\large{\textsuperscript{pis·}kuit}} ‘a kind of fish’;', '',
        ))))
        self.assertIn('吉器切', commentary)
        self.assertIn('古器切', commentary)
        self.assertIn('level 渠追切 and rising 求癸切', commentary)
        self.assertIn('Lin Yiguang', commentary)
        self.assertNotIn('\n瞡\n', body)
        self.assertNotIn('\n𢜽\n', body)

    def test_standalone_curated_preview_uses_effective_reading(self):
        with tempfile.TemporaryDirectory() as name:
            dest = Path(name)
            subprocess.run([
                sys.executable, str(ROOT / 'scripts/render_curated_series.py'),
                '--ids', '05-20', '--output', str(dest / 'preview.tex'),
                '--report-out', str(dest / 'report.md'),
                '--heading-report-out', str(dest / 'heading.md'),
                '--bs-rendering-report-out', str(dest / 'bs.md'),
                '--bs-dedup-audit-report-out', str(dest / 'dedup.md'),
            ], cwd=ROOT, check=True, capture_output=True, text=True)
            preview = (dest / 'preview.tex').read_text(encoding='utf-8')
            self.assertIn('奭', preview)
            self.assertIn('śiek', preview)
            self.assertIn('Baxter and Sagart', preview)

    def test_scoped_authoritative_change_reaches_fresh_book(self):
        # A temporary curation directory is a complete declared input; no
        # integrated snapshot or generated intermediate is edited.
        with tempfile.TemporaryDirectory() as name:
            dest = Path(name)
            source = ROOT / 'data/entries/canonical_curation'
            curation = dest / 'curation'
            curation.mkdir()
            for path in source.glob('*.json'):
                if path.name != '18-12.json':
                    (curation / path.name).symlink_to(path)
            path = source / '18-12.json'
            entry = json.loads(path.read_text(encoding='utf-8'))
            decision = entry['canonical_scoped_decisions'][0]
            for field in ('root', 'base_root', 'display_root'):
                decision['fields'][field]['after'] = 'noyTEST'
            (curation / path.name).write_text(json.dumps(entry, ensure_ascii=False), encoding='utf-8')
            subprocess.run([
                sys.executable, str(ROOT / 'scripts/build_book.py'), '--no-compile',
                '--curation-dir', str(curation), '--output-tex', str(dest / 'book.tex'),
                '--introduction-output', str(dest / 'intro.tex'),
                '--report-out', str(dest / 'report.md'),
            ], cwd=ROOT, check=True, capture_output=True, text=True)
            self.assertIn('\\large{noyTEST}', (dest / 'book.tex').read_text(encoding='utf-8'))

    def test_generated_root_definitions_do_not_collide(self):
        sys.path.insert(0, str(ROOT / 'scripts'))
        import build_book
        import number_phonetic_transcriptions as numbering

        curation = ROOT / 'data/entries/canonical_curation'
        records = build_book.build_authoritative_records(
            ROOT / 'main.tex', ROOT / 'data/entries/integrated_series_manifest.json',
            curation, ROOT / build_book.build_integrated_series.DEFAULT_PILOT_SOURCE)
        build_book.apply_effective_editorial_state(records, curation)
        series = next(r for r in records if r['id'] == '06-13')
        candidates = series['curated_entry']['proposed_additions']
        for graph in ('朕', '栚'):
            matches = [c for c in candidates if c.get('character') == graph and
                       c.get('editorial_phonetic_value', {}).get('value') == 'lym']
            self.assertTrue(matches, graph)
        entries = [r['curated_entry'] for r in records if r.get('curated_entry')]
        definitions = defaultdict(list)
        for occurrence in numbering.iter_integrated_document_root_occurrences(entries, records):
            key = numbering.split_root_ordinal(occurrence['current_root'])
            definitions[key].append(occurrence)
        collisions = {key: values for key, values in definitions.items()
                      if len(values) > 1 and any(value['mutable'] for value in values)}
        self.assertEqual(collisions, {})
