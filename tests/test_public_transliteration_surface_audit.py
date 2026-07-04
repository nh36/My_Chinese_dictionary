from __future__ import annotations

import datetime as dt
import hashlib
import json
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_public_transliteration_surface_audit as surface_audit  # noqa: E402


class PublicTransliterationSurfaceAuditTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.json_path = ROOT / "data/derived/public_transliteration_surface_audit.json"
        cls.report_path = ROOT / "reports/public_transliteration_surface_audit.md"
        cls.book_tex_path = ROOT / "build/book.tex"
        cls.payload: dict = {}
        cls.report_text = ""
        cls.book_tex = ""
        if cls.json_path.exists():
            cls.payload = json.loads(cls.json_path.read_text(encoding="utf-8"))
        if cls.report_path.exists():
            cls.report_text = cls.report_path.read_text(encoding="utf-8")
        if cls.book_tex_path.exists():
            cls.book_tex = cls.book_tex_path.read_text(encoding="utf-8")

    def test_audit_outputs_exist(self) -> None:
        self.assertTrue(
            self.json_path.exists(),
            "Run python3 scripts/build_public_transliteration_surface_audit.py first.",
        )
        self.assertTrue(
            self.report_path.exists(),
            "Run python3 scripts/build_public_transliteration_surface_audit.py first.",
        )

    def test_payload_includes_freshness_metadata(self) -> None:
        if not self.payload:
            self.skipTest("public_transliteration_surface_audit.json not generated.")
        self.assertTrue(self.payload.get("generated_at"))
        self.assertTrue(self.payload.get("source_commit"))
        self.assertEqual(self.payload.get("book_tex_path"), "build/book.tex")
        dt.datetime.fromisoformat(self.payload["generated_at"])
        current_hash = hashlib.sha256(self.book_tex.encode("utf-8")).hexdigest()
        self.assertEqual(self.payload.get("book_tex_sha256"), current_hash)
        self.assertEqual(self.payload.get("book_tex_line_count"), len(self.book_tex.splitlines()))

    def test_payload_counts_match_current_book_tex(self) -> None:
        if not self.payload:
            self.skipTest("public_transliteration_surface_audit.json not generated.")
        analysis = surface_audit.analyze_book_text(self.book_tex)
        self.assertEqual(self.payload.get("category_counts"), analysis["category_counts"])
        for key in (
            "public_raw_engma_occurrences",
            "ordinary_member_subscript_occurrences",
            "suspicious_glottal_roots",
            "source_reconstruction_in_public_roots",
            "entry_surface_checks",
        ):
            self.assertEqual(self.payload.get(key), analysis[key])

    def test_report_embeds_current_metadata_and_counts(self) -> None:
        if not self.payload:
            self.skipTest("public_transliteration_surface_audit.json not generated.")
        self.assertIn(f"- Generated at (UTC): `{self.payload['generated_at']}`", self.report_text)
        self.assertIn(f"- Source commit at audit time: `{self.payload['source_commit']}`", self.report_text)
        self.assertIn(f"- Canonical book TeX SHA-256: `{self.payload['book_tex_sha256']}`", self.report_text)
        for category in surface_audit.CATEGORY_ORDER:
            self.assertIn(surface_audit.render_counts_row(category, self.payload), self.report_text)

    def test_report_does_not_keep_obsolete_engma_surface_examples(self) -> None:
        if not self.payload:
            self.skipTest("public_transliteration_surface_audit.json not generated.")
        if self.payload.get("public_raw_engma_occurrences"):
            self.skipTest("Current audit still reports raw engma occurrences.")
        self.assertIn("None in current canonical book.", self.report_text)
        self.assertNotIn(r"{\large{ŋat", self.report_text)

    def test_target_entry_surface_checks_match_current_book(self) -> None:
        if not self.payload:
            self.skipTest("public_transliteration_surface_audit.json not generated.")
        checks_by_id = {
            check["entry_id"]: check
            for check in self.payload.get("entry_surface_checks", [])
        }
        self.assertEqual(set(checks_by_id), {"21-10", "28-01", "29-12", "29-13"})
        self.assertEqual(checks_by_id["21-10"]["headword_surface_line"], r"{\large{ṅat₂}},")
        self.assertEqual(checks_by_id["29-12"]["headword_surface_line"], r"{\large{ʔit}},")
        self.assertEqual(checks_by_id["29-13"]["headword_surface_line"], r"{\large{ʔit₂}},")
        self.assertIsNone(checks_by_id["29-12"]["first_member_surface_line"])
        self.assertIn("*k-ʔujʔ", checks_by_id["28-01"]["headword_surface_line"] or "")
        self.assertIn("46--47", checks_by_id["28-01"]["headword_surface_line"] or "")


if __name__ == "__main__":
    unittest.main()
