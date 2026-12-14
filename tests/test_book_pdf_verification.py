from __future__ import annotations

import json
import re
import shutil
import subprocess
import sys
import unittest
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from verify_book_pdf import parse_pdf_entry_ids


SECTION_01_REQUIRED_IDS = [
    "01-01",
    "01-02",
    "01-03",
    "01-04",
    "01-05",
    "01-06",
    "01-07",
    "01-08",
    "01-09",
]
SUBSCRIPT_DIGITS = "₀₁₂₃₄₅₆₇₈₉"


class PdfEntryIdExtractionTests(unittest.TestCase):
    def test_inline_series_reference_is_not_a_heading(self):
        bbox = (
            '<page width="595" height="842">'
            '<word xMin="73" yMin="25" xMax="101" yMax="37">35-21</word>'
            '<word xMin="73" yMin="42" xMax="93" yMax="50">01-08</word>'
            '<word xMin="73" yMin="90" xMax="93" yMax="98">35-21</word>'
            '</page>'
        )
        with patch("verify_book_pdf.subprocess.run", return_value=subprocess.CompletedProcess(
            args=[], returncode=0, stdout=bbox
        )):
            ids, _, _ = parse_pdf_entry_ids(Path("book.pdf"))
        self.assertEqual(ids, ["01-08", "35-21"])


class BookPdfVerificationTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.json_path = ROOT / "data/derived/book_pdf_verification.json"
        cls.report_path = ROOT / "reports/book_pdf_verification.md"
        cls.book_tex_path = ROOT / "build/book.tex"
        cls.payload: dict = {}
        cls.book_tex = ""
        if cls.json_path.exists():
            cls.payload = json.loads(cls.json_path.read_text(encoding="utf-8"))
        if cls.book_tex_path.exists():
            cls.book_tex = cls.book_tex_path.read_text(encoding="utf-8")

    def assert_member_surfaces_respect_numbered_headword(
        self,
        head_surface: str,
        member_surfaces: list[str],
    ) -> None:
        ordinal_match = re.search(rf"[{SUBSCRIPT_DIGITS}]+$", head_surface)
        if ordinal_match is None:
            return
        base_surface = head_surface[:ordinal_match.start()]
        for surface in member_surfaces:
            if surface == base_surface:
                self.fail(
                    "Numbered headword surface must not have an ordinary member rendered as bare matching base root."
                )

    def test_verification_outputs_exist(self) -> None:
        self.assertTrue(
            self.json_path.exists(),
            "Run python3 scripts/verify_book_pdf.py first.",
        )
        self.assertTrue(
            self.report_path.exists(),
            "Run python3 scripts/verify_book_pdf.py first.",
        )

    def test_json_has_required_keys(self) -> None:
        if not self.payload:
            self.skipTest("book_pdf_verification.json not generated.")
        required = {
            "tex_path",
            "pdf_path",
            "tex_entry_ids",
            "pdf_visible_ids",
            "section_01_required_ids",
            "section_01_order_in_tex",
            "section_01_order_in_pdf_extraction",
            "section_01_missing_from_pdf_extraction",
            "introduction_present_tex",
            "duplicate_introduction_blocks_tex",
            "semantic_section_count_tex",
            "dictionary_section_count_tex",
            "bibliography_present_tex",
            "introduction_before_dictionary_pdf",
            "book_starts_with_dictionary_pdf",
            "pdf_order_matches_tex_visible_subsequence",
        }
        missing = required - set(self.payload.keys())
        self.assertFalse(missing, msg=f"Verification JSON missing keys: {missing}")

    def test_verification_points_to_canonical_paths(self) -> None:
        if not self.payload:
            self.skipTest("book_pdf_verification.json not generated.")
        self.assertEqual(self.payload.get("tex_path"), "build/book.tex")
        self.assertEqual(self.payload.get("pdf_path"), "build/book.pdf")

    def test_book_structure_checks_pass(self) -> None:
        if not self.payload:
            self.skipTest("book_pdf_verification.json not generated.")
        self.assertTrue(self.payload.get("introduction_present_tex"))
        self.assertFalse(self.payload.get("duplicate_introduction_blocks_tex"))
        self.assertEqual(self.payload.get("semantic_section_count_tex"), 1)
        self.assertEqual(self.payload.get("dictionary_section_count_tex"), 1)
        self.assertTrue(self.payload.get("bibliography_present_tex"))
        self.assertTrue(self.payload.get("introduction_before_dictionary_pdf"))
        self.assertFalse(self.payload.get("book_starts_with_dictionary_pdf"))
        self.assertTrue(self.payload.get("pdf_order_matches_tex_visible_subsequence"))

    def test_section_01_required_ids_are_in_order(self) -> None:
        if not self.payload:
            self.skipTest("book_pdf_verification.json not generated.")
        self.assertEqual(self.payload.get("section_01_required_ids"), SECTION_01_REQUIRED_IDS)
        self.assertTrue(self.payload.get("section_01_order_in_tex"))
        self.assertTrue(self.payload.get("section_01_order_in_pdf_extraction"))
        self.assertFalse(
            self.payload.get("section_01_missing_from_pdf_extraction"),
            msg=(
                "Canonical book PDF extraction should include section 01 required IDs: "
                f"{self.payload.get('section_01_missing_from_pdf_extraction')}"
            ),
        )

    def test_long_gu_commentary_is_visible_before_following_entry(self) -> None:
        pdftotext = shutil.which("pdftotext")
        if pdftotext is None:
            self.skipTest("pdftotext is required to verify visible commentary.")
        text = subprocess.check_output(
            [pdftotext, "-raw", str(ROOT / "build/book.pdf"), "-"],
            encoding="utf-8",
        )
        entry = re.search(r"(?m)^01-01\s+(.*?)^01-02\b", text, re.DOTALL)
        self.assertIsNotNone(entry)
        entry_text = re.sub(r"\s+", "", entry.group(1))
        self.assertIn("identificationofthevesselandtheroleof缶remaindisputed", entry_text)

    def test_book_tex_contains_introduction_and_dictionary_once(self) -> None:
        if not self.book_tex:
            self.skipTest("build/book.tex not generated.")
        self.assertIn(r"\markright{Introduction}", self.book_tex)
        self.assertEqual(self.book_tex.count(r"\markright{Introduction}"), 1)
        self.assertEqual(
            len(re.findall(r"\{\\Large\\bfseries\s+Semantic\ Component\ Abbreviations\\par\}", self.book_tex)),
            1,
        )
        self.assertEqual(
            len(re.findall(r"\{\\Large\\bfseries\s+Schuessler\ Series\\par\}", self.book_tex)),
            1,
        )

    def test_book_tex_has_section_01_ids_in_order(self) -> None:
        if not self.book_tex:
            self.skipTest("build/book.tex not generated.")
        positions: list[int] = []
        for gsc_id in SECTION_01_REQUIRED_IDS:
            marker = rf"\paragraph{{\textoversetlarge{{{gsc_id}}}"
            index = self.book_tex.find(marker)
            self.assertNotEqual(index, -1, msg=f"Missing {gsc_id} in build/book.tex.")
            positions.append(index)
        self.assertEqual(positions, sorted(positions))

    def test_book_tex_21_10_public_surface_policy(self) -> None:
        if not self.book_tex:
            self.skipTest("build/book.tex not generated.")
        match = re.search(
            r"\\gsctarget\{21-10\}.*?(?=\\pilotentry\{%|\\end\{spacing\})",
            self.book_tex,
            re.DOTALL,
        )
        self.assertIsNotNone(match, msg="Missing 21-10 block in build/book.tex.")
        block = match.group(0)

        self.assertIn(r"{\large{ṅat₂}},", block)
        self.assertNotIn(r"{\large{ŋat", block)
        self.assertRegex(
            block,
            re.compile(r"刈\t%yi4\n\{\\large\{ṅat\\textsuperscript\{·cult\}\}\},"),
        )
        self.assertNotRegex(block, re.compile(r"刈\t%yi4\n\{\\large\{ṅat\}\},"),)
        self.assertRegex(
            block,
            re.compile(r"艾\t%ai4 / yi4 / ài\n\{\\large\{\\textsuperscript\{herb˸\}ṅat\}\},"),
        )
        self.assertNotRegex(
            block,
            re.compile(r"刈\t%yi4\n\{\\large\{ṅat[₀₁₂₃₄₅₆₇₈₉]+\}\},"),
        )
        self.assertNotRegex(
            block,
            re.compile(r"艾\t%ai4 / yi4 / ài\n\{\\large\{\\textsuperscript\{herb˸\}ṅat[₀₁₂₃₄₅₆₇₈₉]+\}\},"),
        )

        head_match = re.search(
            r"\\paragraph\{\\textoversetlarge\{21-10\}\{\\huge\{乂\}\}\}\n\{\\large\{([^}]*)\}\},",
            block,
        )
        self.assertIsNotNone(head_match)
        member_surfaces = re.findall(
            r"\n(?:刈\t%yi4|艾\t%ai4 / yi4 / ài)\n\{\\large\{(.+?)\}\},",
            block,
        )
        self.assert_member_surfaces_respect_numbered_headword(
            head_match.group(1),
            member_surfaces,
        )

    def test_numbered_headword_invariant_rejects_bare_member_surface(self) -> None:
        with self.assertRaises(AssertionError):
            self.assert_member_surfaces_respect_numbered_headword("ṅat₂", ["ṅat"])

    def test_numbered_headword_invariant_allows_semantic_distinction(self) -> None:
        self.assert_member_surfaces_respect_numbered_headword(
            "ṅat₂",
            ["ṅat\\textsuperscript{·cult}", "\\textsuperscript{herb˸}ṅat"],
        )

    def test_book_tex_28_01_has_bs_editorial_note(self) -> None:
        if not self.book_tex:
            self.skipTest("build/book.tex not generated.")
        match = re.search(
            r"\\gsctarget\{28-01\}.*?(?=\\pilotentry\{%|\\end\{spacing\})",
            self.book_tex,
            re.DOTALL,
        )
        self.assertIsNotNone(match, msg="Missing 28-01 block in build/book.tex.")
        block = match.group(0)
        self.assertIn("public root remains ʔuy", block)
        self.assertIn("*k-ʔujʔ", block)

    def test_book_tex_29_12_29_13_visible_order_controls_subscripts(self) -> None:
        if not self.book_tex:
            self.skipTest("build/book.tex not generated.")
        block_2912_match = re.search(
            r"\\gsctarget\{29-12\}.*?(?=\\pilotentry\{%|\\end\{spacing\})",
            self.book_tex,
            re.DOTALL,
        )
        block_2913_match = re.search(
            r"\\gsctarget\{29-13\}.*?(?=\\pilotentry\{%|\\end\{spacing\})",
            self.book_tex,
            re.DOTALL,
        )
        self.assertIsNotNone(block_2912_match, msg="Missing 29-12 block in build/book.tex.")
        self.assertIsNotNone(block_2913_match, msg="Missing 29-13 block in build/book.tex.")
        block_2912 = block_2912_match.group(0)
        block_2913 = block_2913_match.group(0)
        self.assertIn(r"{\large{ʔit}},", block_2912)
        self.assertNotIn(r"{\large{ʔit₂}},", block_2912)
        self.assertIn(r"{\large{ʔit₂}},", block_2913)
        self.assertLess(block_2912_match.start(), block_2913_match.start())


if __name__ == "__main__":
    unittest.main()
