import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from closeout_editorial_mc import CASES, category_display, corrected, corrected_cut, revise_prose, set_display
from editorial_mc_display import cut_form, display_mc, reviewed_surface, validate_mc_display
from mc_baxter_hill import convert
from render_editorial_book import audit_mc_surfaces, suppress_reading


class EditorialMCCloseoutTests(unittest.TestCase):
    def test_existing_yi_is_not_doubled_and_legacy_y_is_corrected(self):
        for old, expected in {
            "yieṅX": "yieṅX", "yae": "yiae", "yaeH": "yiaeH", "yaeX": "yiaeX",
            "yak": "yiak", "yan": "yian", "yaṅ": "yiaṅ", "yaṅH": "yiaṅH", "yaṅX": "yiaṅX",
            "yuH": "yiuH", "yuX": "yiuX", "yuw": "yiuw", "yuwH": "yiuwH", "yuwX": "yiuwX",
            "yuwk": "yiuwk", "yuwng": "yiuwṅ", "yuwṅ": "yiuwṅ", "ywin": "yiwin", "ywəyX": "yiwəyX",
        }.items():
            with self.subTest(old=old):
                self.assertEqual(corrected(old)[0], expected)
                self.assertEqual(validate_mc_display(expected)["division"], 3)

    def test_exact_cloud_initial_does_not_inherit_palatal_glide(self):
        for inherited, category, expected in (
            ("yiew", "云開三B宵平", "ḫiew"), ("yien", "云開三B仙平", "ḫien"),
            ("yiem", "云開三B鹽平", "ḫiem"), ("yiep", "云開三B鹽入", "ḫiep"),
        ):
            self.assertEqual(category_display(inherited, {category})[0], expected)
        self.assertEqual(category_display("yiew", {"云開三B宵平", "以三宵平"})[0], "yiew")

    def test_exact_cut_initial_takes_precedence_over_inherited_sibling(self):
        categories = {"于嬌": {"云開三B宵平"}}
        siblings = {("于嬌", "yiew"): {"yiew"}}
        self.assertEqual(corrected_cut("yiew", "于嬌切", "guangyun", categories, siblings)[0], "ḫiew")
        self.assertEqual(corrected_cut("yiew", "于嬌切", "jiyun", categories, siblings)[0], "yiew")

    def test_exact_rank_evidence_not_just_jwi(self):
        candidate = [("gywieṅ", {"baxter": "gjwieng"})]
        self.assertEqual(category_display("giwieṅ", {"羣合三A清平"}, candidate)[0], "gywieṅ")
        self.assertEqual(category_display("giwieṅ", {"羣合三B清平"}, candidate)[0], "giwieṅ")
        self.assertEqual(category_display("giwieṅ", set(), candidate)[0], "giwieṅ")
        self.assertEqual(convert("xjwit", chongniu_rank=3)["nwh"], "hiwit")
        self.assertIsNone(validate_mc_display("hiwit")["chongniu_rank"])
        self.assertEqual(validate_mc_display("gywieṅ")["chongniu_rank"], 4)

    def test_named_readings_and_raw_evidence(self):
        for key, form in {
            ("09-17", "郢", "yengX"): "yieṅX",
            ("15-08", "䑣", "yuwng"): "yiuwṅ",
            ("24-18", "𢞩", "hiənH"): "hiənH",
            ("28-05", "瑋", "hwiɨyX"): "ḫiwɨyX",
            ("31-22", "怴", "hiwit"): "hiwit",
        }.items():
            result, basis = CASES[key]
            record = {"transcription": key[2], "evidence": {"id": "inherited"}}
            set_display(record, result, basis)
            self.assertEqual(display_mc(record), form)
            self.assertEqual(record["transcription"], key[2])
            self.assertEqual(record["evidence"], {"id": "inherited"})
        self.assertEqual(convert("hjw+jX")["nwh"], "ḫiwɨyX")
        self.assertIn("spelling of 憲", CASES["24-18", "𢞩", "hiənH"][1])
        self.assertIn("catalogue Baxter xwit", CASES["31-22", "怴", "hiwit"][1])
        self.assertIsNone(CASES["07-14", "緹", "thegX"][0])

    def test_working_validator_rejects_bad_notation(self):
        for invalid in ("qa", "xa", "'a", "ʔa", "ꞏa", "·a", "yengX", "yeṅX", "thegX", "haj",
                        "kon", "kæ", "kɛ", "k+", "kah", "kax", "kapH", "katX", "kakX", "khyiwet"):
            with self.subTest(invalid=invalid), self.assertRaises(ValueError):
                validate_mc_display(invalid)
        for form, initial in (("haeH", "h"), ("・a", "・"), ("ḫiwɨyX", "ḫ"), ("ḫaem", "ḫ")):
            self.assertEqual(validate_mc_display(form)["initial"], initial)
        self.assertTrue(validate_mc_display("ḫiwɨyX")["rounding"])
        self.assertEqual(validate_mc_display("ḫiwɨyX")["nucleus"], "ɨ")
        self.assertEqual(validate_mc_display("yiuwṅ")["coda"], "ṅ")

    def test_stale_anchors_and_contradictory_cut(self):
        old = {"transcription": "yaṅ"}
        set_display(old, "yiaṅ", "reviewed y")
        old["transcription"] = "yaṅX"
        with self.assertRaisesRegex(ValueError, "stale"):
            display_mc(old)
        with self.assertRaisesRegex(ValueError, "stale"):
            reviewed_surface("other", {"original": "previous", "form": "new", "basis": "evidence"})
        with self.assertRaisesRegex(ValueError, "philological hold"):
            cut_form({"editorial_cut": {}, "philological_hold": {}})
        node = {"reading": "same", "italic_prefix": r"\textit{",
                "mc_suppress": {"reading": "stale", "original": "thegX", "basis": "duplicate"}}
        with self.assertRaisesRegex(ValueError, "stale"):
            suppress_reading(node, {"transcription": "thegX"})

    def test_rendered_audit_checks_nested_surfaces_and_distinguishes_quotes(self):
        body = (r"\dictreading{yieṅX}\dictcomparison{瓊}{\dictreading{gywieṅ}}"
                r"\dictcharfootnote{a}{\dictprosemc{hiwit}}"
                r"\dictcommentary{Baxter \dictmcquote{yengX}; \dictfanqie{・a}{烏何切}.}"
                r"\dicttranslit{q·la}")
        prefix = r"\begin{document}"
        self.assertEqual(audit_mc_surfaces(prefix + body),
                         dict(dictreading=2, dictprosemc=1, dictmcquote=1, dictfanqie=1))
        for bypass in (r"\textit{yengX}", r"\dictreading{yengX}", r"\dictprosemc{thegX}",
                       r"\dictfanqie{·a}{烏何切}", r"\dictcommentary{inherited ḫak}",
                       r"\dictcommentary{inherited thegX}"):
            with self.subTest(bypass=bypass), self.assertRaises(ValueError):
                audit_mc_surfaces(prefix + body + bypass)
        old = r"printed yieṅ is comparative. The inherited \dictprosemc{yengX} differs from the received reading of 郢."
        self.assertIn(r"Baxter \dictmcquote{yengX}", revise_prose(old))

    def test_unmarked_middle_chinese_in_footnote(self):
        with self.assertRaisesRegex(ValueError, "Unmarked Middle Chinese in footnote"):
            audit_mc_surfaces(r"\begin{document}\dictcharfootnote{a}{The reading is yieṅX.}")

    def test_unmarked_middle_chinese_in_commentary(self):
        with self.assertRaisesRegex(ValueError, "Unmarked Middle Chinese in commentary"):
            audit_mc_surfaces(r"\begin{document}\dictcommentary{The entering reading is ḫak.}")
