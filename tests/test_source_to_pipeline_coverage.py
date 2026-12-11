from __future__ import annotations

import csv
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_coverage_model  # noqa: E402


class SourceToPipelineCoverageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.csv_path = ROOT / "data/derived/source_to_pipeline_coverage.csv"
        cls.json_path = ROOT / "data/derived/source_to_pipeline_coverage.json"
        cls.report_path = ROOT / "reports/source_to_pipeline_coverage.md"
        cls.section_01_report_path = ROOT / "reports/section_01_pipeline_status.md"
        cls.gsc_coverage_report_path = ROOT / "reports/gsc_series_coverage.md"
        cls.pdf_log_path = ROOT / "reports/schuessler_pdf_image_verification_log.md"
        cls.integrated_tex_path = ROOT / "build/generated_integrated_dictionary.tex"
        cls.integrated_pdf_verify_json_path = ROOT / "data/derived/integrated_pdf_order_verification.json"
        cls.overrides_path = ROOT / "data/source_verification/schuessler_series_sequence_overrides.json"
        cls.schuessler_pdf_path = (
            ROOT / "key references/Schuessler, Axel 2009/Schuessler 2009.pdf"
        )

        cls.rows: list[dict[str, str]] = []
        cls.coverage_json: dict = {}
        cls.report_text = ""
        cls.section_01_report_text = ""
        cls.gsc_coverage_report_text = ""
        cls.pdf_log_text = ""
        cls.integrated_tex_text = ""
        cls.integrated_pdf_verify_json: dict = {}
        cls.corrected_source_ids: set[str] = set()

        if cls.csv_path.exists():
            with cls.csv_path.open(newline="", encoding="utf-8") as fh:
                cls.rows = list(csv.DictReader(fh))
        if cls.json_path.exists():
            cls.coverage_json = json.loads(cls.json_path.read_text(encoding="utf-8"))
        if cls.report_path.exists():
            cls.report_text = cls.report_path.read_text(encoding="utf-8")
        if cls.section_01_report_path.exists():
            cls.section_01_report_text = cls.section_01_report_path.read_text(encoding="utf-8")
        if cls.gsc_coverage_report_path.exists():
            cls.gsc_coverage_report_text = cls.gsc_coverage_report_path.read_text(encoding="utf-8")
        if cls.pdf_log_path.exists():
            cls.pdf_log_text = cls.pdf_log_path.read_text(encoding="utf-8")
        if cls.integrated_tex_path.exists():
            cls.integrated_tex_text = cls.integrated_tex_path.read_text(encoding="utf-8")
        if cls.integrated_pdf_verify_json_path.exists():
            cls.integrated_pdf_verify_json = json.loads(
                cls.integrated_pdf_verify_json_path.read_text(encoding="utf-8")
            )

        if cls.schuessler_pdf_path.exists():
            headers = build_coverage_model.parse_schuessler_headers(
                cls.schuessler_pdf_path,
                overrides_path=cls.overrides_path,
                apply_overrides=True,
            )
            cls.corrected_source_ids = {h["gsc_id"] for h in headers}

    def _rows_by_id(self) -> dict[str, list[dict[str, str]]]:
        index: dict[str, list[dict[str, str]]] = {}
        for row in self.rows:
            index.setdefault(row["gsc_id"], []).append(row)
        return index

    def test_source_to_pipeline_outputs_exist(self) -> None:
        self.assertTrue(self.csv_path.exists(), "Run scripts/audit_source_to_pipeline_coverage.py first.")
        self.assertTrue(self.json_path.exists(), "Run scripts/audit_source_to_pipeline_coverage.py first.")
        self.assertTrue(self.report_path.exists(), "Run scripts/audit_source_to_pipeline_coverage.py first.")
        self.assertTrue(
            self.section_01_report_path.exists(),
            "Run scripts/audit_source_to_pipeline_coverage.py first.",
        )

    def test_source_to_pipeline_csv_has_required_columns(self) -> None:
        if not self.rows:
            self.skipTest("source_to_pipeline_coverage.csv not yet generated.")
        required = {
            "gsc_id",
            "rhyme_section",
            "series_number",
            "k_tokens",
            "source_page_number",
            "is_cross_reference_only",
            "has_k_reference",
            "source_capture_method",
            "verification_method",
            "present_in_current_main_tex",
            "present_in_earlier_pilot_tex",
            "packet_json_present",
            "curation_json_present",
            "in_promote_default_ids",
            "in_render_default_ids",
            "rendered_in_generated_curated_tex",
            "rendered_in_generated_integrated_tex",
            "rendered_in_any_generated_tex",
            "integrated_pdf_verified",
            "present_in_integrated_series_json",
            "integrated_render_mode",
            "current_pipeline_status",
        }
        actual = set(self.rows[0].keys())
        missing = required - actual
        self.assertFalse(missing, msg=f"Missing required columns: {missing}")

    def test_source_to_pipeline_matches_corrected_source_inventory(self) -> None:
        if not self.rows:
            self.skipTest("source_to_pipeline_coverage.csv not yet generated.")
        if not self.corrected_source_ids:
            self.skipTest("Corrected source IDs not available.")
        csv_ids = {row["gsc_id"] for row in self.rows}
        self.assertEqual(
            csv_ids,
            self.corrected_source_ids,
            msg="source_to_pipeline_coverage ID set must exactly match corrected Schuessler source IDs.",
        )

    def test_every_corrected_source_id_has_exactly_one_pipeline_status(self) -> None:
        if not self.rows:
            self.skipTest("source_to_pipeline_coverage.csv not yet generated.")
        by_id = self._rows_by_id()
        bad_duplicates = {g: len(rows) for g, rows in by_id.items() if len(rows) != 1}
        self.assertFalse(
            bad_duplicates,
            msg=f"Each corrected source ID must have exactly one row/status: {bad_duplicates}",
        )
        blank = [g for g, rows in by_id.items() if not rows[0].get("current_pipeline_status", "").strip()]
        self.assertFalse(blank, msg=f"Rows missing current_pipeline_status: {blank[:20]}")

    def test_no_corrected_source_id_is_absent_from_source_to_pipeline_report(self) -> None:
        if not self.report_text:
            self.skipTest("source_to_pipeline_coverage.md not yet generated.")
        if not self.corrected_source_ids:
            self.skipTest("Corrected source IDs not available.")
        missing = [g for g in sorted(self.corrected_source_ids) if f"`{g}`" not in self.report_text]
        self.assertFalse(
            missing,
            msg=f"Corrected source IDs missing from report: {missing[:20]}",
        )

    def test_section_01_has_73_rows(self) -> None:
        if not self.rows:
            self.skipTest("source_to_pipeline_coverage.csv not yet generated.")
        section_rows = [r for r in self.rows if int(r["rhyme_section"]) == 1]
        self.assertEqual(len(section_rows), 73, msg=f"Expected 73 rows for section 01, got {len(section_rows)}")

    def test_source_tables_with_header_cross_references_are_source_only(self) -> None:
        if not self.rows:
            self.skipTest("source_to_pipeline_coverage.csv not yet generated.")
        by_id = {row["gsc_id"]: row for row in self.rows}
        for series_id in ("01-08", "29-05", "35-01"):
            with self.subTest(series_id=series_id):
                row = by_id[series_id]
                self.assertEqual(row["is_cross_reference_only"], "no")
                self.assertEqual(row["current_pipeline_status"], "source_only_no_packet")

    def test_section_01_target_ids_have_explicit_statuses(self) -> None:
        if not self.rows:
            self.skipTest("source_to_pipeline_coverage.csv not yet generated.")
        targets = ["01-09", "01-20", "01-40", "01-41", "01-46", "01-47", "01-51"]
        by_id = {row["gsc_id"]: row for row in self.rows}
        missing = [g for g in targets if g not in by_id]
        self.assertFalse(missing, msg=f"Target IDs must not be dropped: {missing}")
        for gsc_id in targets:
            status = by_id[gsc_id].get("current_pipeline_status", "").strip()
            self.assertTrue(status, msg=f"{gsc_id} must have an explicit pipeline status")

    def test_section_01_report_mentions_highlighted_ids(self) -> None:
        if not self.section_01_report_text:
            self.skipTest("section_01_pipeline_status.md not yet generated.")
        self.assertIn("`01-08`", self.section_01_report_text)
        for gsc_id in ("01-09", "01-20", "01-40", "01-41", "01-46", "01-47", "01-51"):
            self.assertIn(f"`{gsc_id}`", self.section_01_report_text)

    def test_section_01_report_distinguishes_curated_and_integrated_render_fields(self) -> None:
        if not self.section_01_report_text:
            self.skipTest("section_01_pipeline_status.md not yet generated.")
        self.assertIn("Curated TeX", self.section_01_report_text)
        self.assertIn("Integrated TeX", self.section_01_report_text)
        self.assertIn("Any generated TeX", self.section_01_report_text)
        self.assertIn("Integrated PDF verified", self.section_01_report_text)

    def test_section_01_hand_baseline_ids_are_rendered_in_integrated_tex(self) -> None:
        if not self.rows:
            self.skipTest("source_to_pipeline_coverage.csv not yet generated.")
        by_id = {row["gsc_id"]: row for row in self.rows}
        for gsc_id in ("01-02", "01-03", "01-04", "01-05", "01-06", "01-07"):
            row = by_id.get(gsc_id)
            self.assertIsNotNone(row, msg=f"{gsc_id} must be present in source-to-pipeline coverage.")
            if row:
                self.assertEqual(
                    row.get("rendered_in_generated_integrated_tex"),
                    "yes",
                    msg=f"{gsc_id} should be rendered in generated integrated TeX.",
                )
                self.assertEqual(
                    row.get("rendered_in_any_generated_tex"),
                    "yes",
                    msg=f"{gsc_id} should be marked rendered in any generated TeX.",
                )

    def test_integrated_tex_contains_section_01_hand_entries_before_01_09(self) -> None:
        if not self.integrated_tex_text:
            self.skipTest("build/generated_integrated_dictionary.tex not found.")
        order = [
            "01-01",
            "01-02",
            "01-03",
            "01-04",
            "01-05",
            "01-06",
            "01-07",
            "01-09",
        ]
        positions = []
        for gsc_id in order:
            marker = rf"\paragraph{{\textoversetlarge{{{gsc_id}}}"
            index = self.integrated_tex_text.find(marker)
            self.assertNotEqual(index, -1, msg=f"Missing {gsc_id} in integrated TeX.")
            positions.append(index)
        self.assertEqual(
            positions,
            sorted(positions),
            msg="Integrated TeX should list section 01 hand entries in expected order before 01-09.",
        )

    def test_integrated_pdf_verification_accounts_for_section_01_hand_entries(self) -> None:
        if not self.integrated_pdf_verify_json:
            self.skipTest("integrated_pdf_order_verification.json not generated.")
        visible_ids = set(self.integrated_pdf_verify_json.get("pdf_visible_ids", []))
        required = {"01-01", "01-02", "01-03", "01-04", "01-05", "01-06", "01-07", "01-09"}
        missing = sorted(required - visible_ids)
        self.assertFalse(
            missing,
            msg=(
                "Integrated PDF verification should account for section 01 hand entries. "
                f"Missing from extraction: {missing}"
            ),
        )

    def test_gsc_coverage_report_uses_corrected_inventory_total(self) -> None:
        if not self.gsc_coverage_report_text:
            self.skipTest("gsc_series_coverage.md not found.")
        if not self.corrected_source_ids:
            self.skipTest("Corrected source IDs not available.")
        expected_total = len(self.corrected_source_ids)
        expected_line = (
            f"- Corrected Schuessler source inventory (`apply_overrides=True`): {expected_total}"
        )
        self.assertIn(
            expected_line,
            self.gsc_coverage_report_text,
            msg="gsc_series_coverage.md should report corrected source total, not stale parser-only totals.",
        )
        if expected_total == 1305:
            self.assertNotIn(
                "- Total GSC series headers extracted from Schuessler PDF: 1304",
                self.gsc_coverage_report_text,
                msg="Stale 1304 total should not remain once corrected source total is 1305.",
            )
        self.assertIn("main.tex coverage only", self.gsc_coverage_report_text)
        self.assertIn("Source IDs missing from current `main.tex`", self.gsc_coverage_report_text)

    def test_pdf_image_verification_log_no_longer_claims_true_disagreements_for_32_35_33_10(self) -> None:
        if not self.pdf_log_text:
            self.skipTest("schuessler_pdf_image_verification_log.md not found.")
        self.assertNotIn(
            "### 32-35 (p348) — genuine Schuessler/Wikiversity disagreement",
            self.pdf_log_text,
        )
        self.assertNotIn(
            "### 33-10 (p352) — genuine Schuessler/Wikiversity disagreement",
            self.pdf_log_text,
        )
        self.assertNotRegex(
            self.pdf_log_text,
            r"32-35[\s\S]*Remains as `true-k-token-disagreement`",
        )
        self.assertNotRegex(
            self.pdf_log_text,
            r"33-10[\s\S]*Remains as[\s\S]*`true-k-token-disagreement`",
        )
        self.assertIn("32-35 (p348) — Wikiversity CGSR digit-swap typo; Schuessler confirmed", self.pdf_log_text)
        self.assertIn("33-10 (p352) — Wikiversity CGSR digit-swap typo; Schuessler confirmed", self.pdf_log_text)


if __name__ == "__main__":
    unittest.main()
