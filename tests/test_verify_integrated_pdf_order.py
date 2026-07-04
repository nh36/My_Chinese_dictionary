from __future__ import annotations

import json
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class VerifyIntegratedPdfOrderTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.json_path = ROOT / "data/derived/integrated_pdf_order_verification.json"
        cls.report_path = ROOT / "reports/integrated_pdf_order_verification.md"
        cls.payload: dict = {}
        if cls.json_path.exists():
            cls.payload = json.loads(cls.json_path.read_text(encoding="utf-8"))

    def test_verification_outputs_exist(self) -> None:
        self.assertTrue(
            self.json_path.exists(),
            "Run scripts/verify_integrated_pdf_order.py first.",
        )
        self.assertTrue(
            self.report_path.exists(),
            "Run scripts/verify_integrated_pdf_order.py first.",
        )

    def test_json_has_required_keys(self) -> None:
        if not self.payload:
            self.skipTest("integrated_pdf_order_verification.json not generated.")
        required = {
            "tex_path",
            "pdf_path",
            "tex_ids",
            "pdf_visible_ids",
            "tex_ids_missing_from_pdf_extraction",
            "pdf_order_matches_tex_visible_subsequence",
            "section_01_required_ids",
            "section_01_missing_from_pdf_extraction",
        }
        missing = required - set(self.payload.keys())
        self.assertFalse(missing, msg=f"Verification JSON missing keys: {missing}")

    def test_section_01_required_ids_are_accounted_for(self) -> None:
        if not self.payload:
            self.skipTest("integrated_pdf_order_verification.json not generated.")
        missing = self.payload.get("section_01_missing_from_pdf_extraction", [])
        self.assertFalse(
            missing,
            msg=f"Integrated PDF extraction did not account for section 01 IDs: {missing}",
        )

    def test_pdf_order_matches_tex_visible_subsequence(self) -> None:
        if not self.payload:
            self.skipTest("integrated_pdf_order_verification.json not generated.")
        self.assertTrue(
            self.payload.get("pdf_order_matches_tex_visible_subsequence"),
            msg="Integrated PDF order should match the visible TeX subsequence.",
        )


if __name__ == "__main__":
    unittest.main()
