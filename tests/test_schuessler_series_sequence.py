"""Tests for Schuessler series sequence integrity audit.

After the source-verification pass (commit following 1ff5d2f), the corrected
source inventory produced by parse_schuessler_headers() must satisfy:
  - Every section is corrected-contiguous OR has a verified true source gap.
  - No section has unresolved gaps.
  - No duplicate normalised GSC IDs.
  - All rendered/default/curation/packet IDs are within the corrected source set.
  - Specific parser repairs (OCR l-for-1, split-line, cf-K, no-K, parenthesized-K)
    produce the expected corrected source IDs.
"""
from __future__ import annotations

import csv
import json
import re
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))


class SchuesslerSeriesSequenceTests(unittest.TestCase):
    """Source-integrity tests for the Schuessler series sequence audit."""

    @classmethod
    def setUpClass(cls) -> None:
        cls.audit_json_path = ROOT / "data/derived/schuessler_series_sequence_audit.json"
        cls.audit_csv_path = ROOT / "data/derived/schuessler_series_sequence_audit.csv"
        cls.report_path = ROOT / "reports/schuessler_series_sequence_audit.md"
        cls.overrides_path = ROOT / "data/source_verification/schuessler_series_sequence_overrides.json"

        cls.audit_data: dict = {}
        cls.csv_rows: list[dict] = []
        cls.overrides: dict = {}
        if cls.audit_json_path.exists():
            cls.audit_data = json.loads(cls.audit_json_path.read_text(encoding="utf-8"))
        if cls.audit_csv_path.exists():
            with cls.audit_csv_path.open(newline="", encoding="utf-8") as fh:
                cls.csv_rows = list(csv.DictReader(fh))
        if cls.overrides_path.exists():
            cls.overrides = json.loads(cls.overrides_path.read_text(encoding="utf-8"))

    # ------------------------------------------------------------------
    # Audit data existence
    # ------------------------------------------------------------------

    def test_audit_json_exists(self) -> None:
        self.assertTrue(
            self.audit_json_path.exists(),
            msg="Run python3 scripts/audit_schuessler_series_sequence.py first.",
        )

    def test_audit_csv_exists(self) -> None:
        self.assertTrue(self.audit_csv_path.exists())

    def test_audit_report_exists(self) -> None:
        self.assertTrue(self.report_path.exists())

    def test_overrides_file_exists(self) -> None:
        self.assertTrue(self.overrides_path.exists())

    # ------------------------------------------------------------------
    # Audit data well-formedness
    # ------------------------------------------------------------------

    def test_audit_json_has_required_keys(self) -> None:
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        for key in ("metadata", "section_summaries"):
            self.assertIn(key, self.audit_data)

    def test_audit_csv_has_required_columns(self) -> None:
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        required = {
            "gsc_id", "rhyme_section", "series_number",
            "corrected_source_id", "capture_method",
            "visual_verification_status", "source_page_number",
            "packet_json_present", "curation_json_present",
            "rendered_in_generated_tex",
        }
        actual = set(self.csv_rows[0].keys())
        missing = required - actual
        self.assertFalse(missing, msg=f"Audit CSV missing columns: {missing}")

    def test_audit_covers_all_38_sections(self) -> None:
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        coverage_path = ROOT / "reports/gsc_series_coverage.md"
        if not coverage_path.exists():
            self.skipTest("gsc_series_coverage.md not found.")
        coverage_text = coverage_path.read_text(encoding="utf-8")
        coverage_sections = {int(m.group(1)) for m in re.finditer(r"^\|\s*(\d{2})\s*\|", coverage_text, re.MULTILINE)}
        audit_sections = {s["rhyme_section"] for s in self.audit_data.get("section_summaries", [])}
        missing = coverage_sections - audit_sections
        self.assertFalse(missing, msg=f"Sections in coverage report not in audit: {sorted(missing)}")

    # ------------------------------------------------------------------
    # Core: no unresolved gaps
    # ------------------------------------------------------------------

    def test_no_unresolved_source_gaps(self) -> None:
        """Zero rows should have visual_verification_status = 'unresolved'.

        After the source-verification pass, every previously-unresolved ID must
        be classified as either corrected-source-id or verified-true-source-gap.
        """
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        unresolved = [r["gsc_id"] for r in self.csv_rows if r.get("visual_verification_status") == "unresolved"]
        self.assertFalse(
            unresolved,
            msg=f"Unresolved source gaps remain: {unresolved}. Run source verification.",
        )

    def test_every_section_corrected_contiguous_or_verified_true_gap(self) -> None:
        """Every section must be either corrected-contiguous or verified-true-source-gap."""
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        allowed = {"corrected-contiguous", "verified-true-source-gap"}
        bad = [
            f"Section {s['rhyme_section']:02d}: {s['corrected_sequence_status']}"
            for s in self.audit_data.get("section_summaries", [])
            if s.get("corrected_sequence_status") not in allowed
        ]
        self.assertFalse(
            bad,
            msg="Sections with unacceptable sequence status: " + ", ".join(bad),
        )

    def test_unresolved_section_count_is_zero(self) -> None:
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        count = self.audit_data.get("metadata", {}).get("unresolved_section_count", -1)
        self.assertEqual(count, 0, msg=f"Expected 0 unresolved sections, got {count}")

    def test_no_duplicate_corrected_gsc_ids(self) -> None:
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        from collections import Counter
        corrected = [r["gsc_id"] for r in self.csv_rows if r.get("corrected_source_id") == "yes"]
        counts = Counter(corrected)
        dups = {k: v for k, v in counts.items() if v > 1}
        self.assertFalse(dups, msg=f"Duplicate corrected GSC IDs: {dups}")

    def test_corrected_source_has_source_page_for_standard_headers(self) -> None:
        """Standard-parsed headers must have source pages; overrides may not."""
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        missing_page = [
            r["gsc_id"] for r in self.csv_rows
            if r.get("corrected_source_id") == "yes"
            and r.get("capture_method") == "standard"
            and not r.get("source_page_number")
        ]
        self.assertFalse(missing_page, msg=f"Standard headers with no source page: {missing_page[:20]}")

    # ------------------------------------------------------------------
    # Specific parser repairs required
    # ------------------------------------------------------------------

    def test_ocr_l_for_1_ids_present_in_corrected_set(self) -> None:
        """OCR l-for-1 repairs must produce corrected source IDs."""
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        corrected_ids = {r["gsc_id"] for r in self.csv_rows if r.get("corrected_source_id") == "yes"}
        required = {"11-01", "11-02", "11-03", "11-04", "16-04", "16-05",
                    "04-60", "12-17", "13-28", "13-29", "18-01", "24-04", "25-04"}
        missing = required - corrected_ids
        self.assertFalse(missing, msg=f"OCR-l-repaired IDs missing from corrected set: {missing}")

    def test_split_line_headers_in_corrected_set(self) -> None:
        """Split-line headers must produce corrected source IDs."""
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        corrected_ids = {r["gsc_id"] for r in self.csv_rows if r.get("corrected_source_id") == "yes"}
        required = {"01-11", "01-23", "01-60", "03-53", "05-22", "06-08", "07-01", "08-06", "12-04", "12-06"}
        missing = required - corrected_ids
        self.assertFalse(missing, msg=f"Split-line IDs missing from corrected set: {missing}")

    def test_cf_k_header_in_corrected_set(self) -> None:
        """cf. K. variant header 13-63 must be in the corrected set."""
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        corrected_ids = {r["gsc_id"] for r in self.csv_rows if r.get("corrected_source_id") == "yes"}
        self.assertIn("13-63", corrected_ids, msg="13-63 (cf. K.) missing from corrected set")

    def test_parenthesized_k_in_corrected_set(self) -> None:
        """Parenthesized K number 29-40 must be in the corrected set."""
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        corrected_ids = {r["gsc_id"] for r in self.csv_rows if r.get("corrected_source_id") == "yes"}
        self.assertIn("29-40", corrected_ids, msg="29-40 (parenthesized K) missing from corrected set")

    def test_no_k_headers_in_corrected_set(self) -> None:
        """No-K-number headers from source verification must be present."""
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        corrected_ids = {r["gsc_id"] for r in self.csv_rows if r.get("corrected_source_id") == "yes"}
        # Sample of the 24+ no-K entries verified on the PDF pages
        sample = {"01-55", "03-51", "04-46", "06-07", "07-17", "07-30",
                  "07-32", "08-20", "08-23", "13-49", "38-01"}
        missing = sample - corrected_ids
        self.assertFalse(missing, msg=f"No-K headers missing from corrected set: {missing}")

    def test_38_01_in_corrected_set(self) -> None:
        """38-01 (first entry in section 38, no K number) must be present."""
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        corrected_ids = {r["gsc_id"] for r in self.csv_rows if r.get("corrected_source_id") == "yes"}
        self.assertIn("38-01", corrected_ids, msg="38-01 missing from corrected set")

    def test_lettered_additions_file_exists(self) -> None:
        path = ROOT / "data/derived/schuessler_lettered_additions.json"
        self.assertTrue(path.exists(), "Run audit_schuessler_series_sequence.py first.")

    def test_lettered_additions_detected(self) -> None:
        path = ROOT / "data/derived/schuessler_lettered_additions.json"
        if not path.exists():
            self.skipTest("Lettered additions file not yet generated.")
        data = json.loads(path.read_text(encoding="utf-8"))
        ids = [r["lettered_source_id"] for r in data]
        self.assertIn("19-18A", ids, msg="19-18A not found in lettered additions")

    def test_lettered_additions_not_in_numeric_sequence(self) -> None:
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        numeric_ids = {r["gsc_id"] for r in self.csv_rows}
        self.assertNotIn("19-18A", numeric_ids, msg="19-18A should not appear as a numeric source ID")

    def test_section_19_has_lettered_addition_reported(self) -> None:
        if not self.report_path.exists():
            self.skipTest("Report not generated.")
        report_text = self.report_path.read_text(encoding="utf-8")
        self.assertIn("19-18A", report_text, msg="Report should mention 19-18A as a lettered addition")

    def test_numeric_contiguity_separate_from_lettered(self) -> None:
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        sec19 = next(
            (s for s in self.audit_data.get("section_summaries", []) if s["rhyme_section"] == 19),
            None,
        )
        if sec19 is None:
            self.skipTest("Section 19 not found in audit data.")
        self.assertEqual(
            sec19.get("unresolved_count"), 0,
            msg=f"Section 19 should have 0 unresolved gaps; got {sec19.get('unresolved_count')}",
        )

    # ------------------------------------------------------------------
    # Verified true source gaps
    # ------------------------------------------------------------------

    def test_19_20_is_now_in_corrected_source_set(self) -> None:
        """19-20 was confirmed by PDF image inspection (p248) to be present in Schuessler
        as '19-20 = K. 1238jk'. It must now be in the corrected source set, NOT a true gap."""
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        corrected_ids = {r["gsc_id"] for r in self.csv_rows if r.get("corrected_source_id") == "yes"}
        self.assertIn("19-20", corrected_ids, msg="19-20 must be in corrected source set after PDF-image verification")
        # Also confirm it is NOT in verified_true_source_gaps
        if self.overrides:
            true_gaps = self.overrides.get("verified_true_source_gaps", {})
            self.assertNotIn("19-20", true_gaps, msg="19-20 must NOT be in verified_true_source_gaps after image verification")

    def test_no_verified_true_source_gaps_after_image_verification(self) -> None:
        """After PDF-image verification, there are no remaining verified true source gaps.
        All previously-claimed gaps have been confirmed as extraction failures.
        19-20 was previously treated as a gap but PDF-image inspection confirmed it IS
        in Schuessler as '19-20 = K. 1238jk'."""
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        count = self.audit_data.get("metadata", {}).get("true_gap_count", -1)
        self.assertEqual(
            count, 0,
            msg=f"Expected 0 verified true source gaps after image verification, got {count}",
        )

    def test_all_38_sections_corrected_contiguous(self) -> None:
        """After PDF-image verification, all 38 Schuessler sections are corrected-contiguous."""
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        count = self.audit_data.get("metadata", {}).get("contiguous_count", -1)
        section_count = self.audit_data.get("metadata", {}).get("section_count", -1)
        self.assertEqual(
            count, 38,
            msg=f"Expected 38 contiguous sections, got {count}/{section_count}",
        )

    def test_19_20_k_tokens_are_1238j_and_1238k(self) -> None:
        """19-20 has K tokens 1238j; 1238k (expanded from compact '1238jk' in source)."""
        if not self.overrides:
            self.skipTest("Overrides file not yet created.")
        info = (self.overrides.get("verified_source_ids") or {}).get("19-20", {})
        k_tokens = info.get("k_tokens", [])
        self.assertIn("1238j", k_tokens, msg="19-20 k_tokens must include '1238j'")
        self.assertIn("1238k", k_tokens, msg="19-20 k_tokens must include '1238k'")

    def test_multi_letter_k_suffix_expansion(self) -> None:
        """Compact two-consecutive-letter K suffixes are expanded correctly."""
        import build_coverage_model
        cases = [
            ("1238jk", ["1238j", "1238k"]),
            ("1070mn", ["1070m", "1070n"]),
            ("1240fg", ["1240f", "1240g"]),
            ("1238j", ["1238j"]),   # single letter — no expansion
            ("50", ["50"]),         # no suffix — no expansion
        ]
        for blob, expected in cases:
            tokens, _ = build_coverage_model.expand_k_token_blob(blob)
            self.assertEqual(
                tokens, expected,
                msg=f"K-token blob {blob!r} expanded to {tokens}, expected {expected}",
            )

    def test_13_07A_k_tokens_include_both_1070m_and_1070n(self) -> None:
        """13-07A K token '1070mn' must expand to 1070m and 1070n."""
        path = ROOT / "data/derived/schuessler_lettered_additions.json"
        if not path.exists():
            self.skipTest("Lettered additions file not yet generated.")
        data = json.loads(path.read_text(encoding="utf-8"))
        row = next((r for r in data if r.get("lettered_source_id") == "13-07A"), None)
        self.assertIsNotNone(row, msg="13-07A not found in lettered additions")
        if row:
            k_tokens = row.get("k_tokens", [])
            self.assertIn("1070m", k_tokens, msg="13-07A must have k_token 1070m")
            self.assertIn("1070n", k_tokens, msg="13-07A must have k_token 1070n")

    # ------------------------------------------------------------------
    # Rendered / default IDs vs corrected source set
    # ------------------------------------------------------------------

    def test_rendered_ids_within_corrected_source_set(self) -> None:
        """All \\gsctarget IDs in generated TeX must be within corrected source set."""
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        outside = self.audit_data.get("metadata", {}).get("outside_render_ids", [])
        self.assertFalse(
            outside,
            msg=f"Rendered IDs outside corrected source set: {outside}",
        )

    def test_render_default_ids_within_corrected_source_set(self) -> None:
        """render_curated_series.DEFAULT_IDS must be within corrected source set."""
        try:
            import render_curated_series
        except ImportError:
            self.skipTest("render_curated_series not importable.")
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        corrected_ids = {r["gsc_id"] for r in self.csv_rows if r.get("corrected_source_id") == "yes"}
        outside = sorted(gid for gid in render_curated_series.DEFAULT_IDS if gid not in corrected_ids)
        self.assertFalse(outside, msg=f"render DEFAULT_IDS outside corrected source: {outside[:20]}")

    def test_promote_default_ids_within_corrected_source_set(self) -> None:
        """promote_series_packets.DEFAULT_IDS must be within corrected source set."""
        try:
            import promote_series_packets
        except ImportError:
            self.skipTest("promote_series_packets not importable.")
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        corrected_ids = {r["gsc_id"] for r in self.csv_rows if r.get("corrected_source_id") == "yes"}
        promote_ids = getattr(promote_series_packets, "DEFAULT_IDS", [])
        outside = sorted(gid for gid in promote_ids if gid not in corrected_ids)
        self.assertFalse(outside, msg=f"promote DEFAULT_IDS outside corrected source: {outside[:20]}")

    # ------------------------------------------------------------------
    # Report content integrity
    # ------------------------------------------------------------------

    def test_report_mentions_all_sections(self) -> None:
        if not self.report_path.exists() or not self.audit_data:
            self.skipTest("Report or audit data not available.")
        report_text = self.report_path.read_text(encoding="utf-8")
        for s in self.audit_data.get("section_summaries", []):
            self.assertIn(f"| {s['rhyme_section']:02d} |", report_text)

    def test_report_contains_source_page_reference(self) -> None:
        if not self.report_path.exists():
            self.skipTest("Report not generated.")
        report_text = self.report_path.read_text(encoding="utf-8")
        self.assertIn("Primary source:", report_text)
        self.assertIn("Schuessler 2009", report_text)

    def test_report_contains_verified_source_decisions(self) -> None:
        """The report must document the source verification decisions."""
        if not self.report_path.exists():
            self.skipTest("Report not generated.")
        report_text = self.report_path.read_text(encoding="utf-8")
        # The report should mention the source verification section
        self.assertIn("Source verification decisions", report_text)

    def test_report_remaining_unresolved_says_none(self) -> None:
        if not self.report_path.exists():
            self.skipTest("Report not generated.")
        report_text = self.report_path.read_text(encoding="utf-8")
        self.assertIn("## Remaining unresolved source gaps", report_text)
        self.assertIn("None.", report_text)

    def test_report_distinguishes_source_gaps_from_render_gaps(self) -> None:
        if not self.report_path.exists():
            self.skipTest("Report not generated.")
        report_text = self.report_path.read_text(encoding="utf-8")
        self.assertIn("Source gap", report_text)
        # Must NOT conflate "not rendered" with "missing from source"
        self.assertNotIn("missing from source", report_text.lower())

    # ------------------------------------------------------------------
    # Build coverage model API backward compatibility
    # ------------------------------------------------------------------

    def test_parse_schuessler_headers_returns_corrected_set(self) -> None:
        """parse_schuessler_headers() with apply_overrides=True must include repaired IDs."""
        import build_coverage_model
        from pathlib import Path as P
        pdf = ROOT / "key references/Schuessler, Axel 2009/Schuessler 2009.pdf"
        if not pdf.exists():
            self.skipTest("Schuessler PDF not available.")
        headers = build_coverage_model.parse_schuessler_headers(pdf, apply_overrides=True)
        header_ids = {h["gsc_id"] for h in headers}
        # Spot-check specific repairs
        for gid in ("11-01", "11-02", "13-63", "29-40", "38-01", "01-55", "07-01"):
            self.assertIn(gid, header_ids, msg=f"{gid} missing from parse_schuessler_headers output")
        # 19-20 IS now in the corrected set (confirmed by PDF-image as '19-20 = K. 1238jk')
        self.assertIn("19-20", header_ids, msg="19-20 should be in corrected source set after PDF-image verification")

    def test_parse_schuessler_headers_without_overrides_misses_no_k_entries(self) -> None:
        """Without overrides, no-K and OCR-l entries will be present due to parser improvements."""
        import build_coverage_model
        from pathlib import Path as P
        pdf = ROOT / "key references/Schuessler, Axel 2009/Schuessler 2009.pdf"
        if not pdf.exists():
            self.skipTest("Schuessler PDF not available.")
        # With the new parser, OCR-l and no-K headers are captured even without overrides
        headers = build_coverage_model.parse_schuessler_headers(pdf, apply_overrides=False)
        header_ids = {h["gsc_id"] for h in headers}
        # These are parser-repaired even without overrides
        self.assertIn("11-01", header_ids, msg="11-01 (OCR-l) missing without overrides")
        self.assertIn("07-01", header_ids, msg="07-01 (split-line) missing without overrides")
        self.assertIn("01-55", header_ids, msg="01-55 (no-K) missing without overrides")

    def test_wikiversity_crosscheck_files_exist(self) -> None:
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        json_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.json"
        self.assertTrue(csv_path.exists(), "Run build_wikiversity_gsc_crosscheck.py first (CSV missing).")
        self.assertTrue(json_path.exists(), "Run build_wikiversity_gsc_crosscheck.py first (JSON missing).")

    def test_wikiversity_crosscheck_has_required_columns(self) -> None:
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        if not csv_path.exists():
            self.skipTest("Wikiversity crosscheck CSV not yet generated.")
        with csv_path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        if not rows:
            self.skipTest("Wikiversity crosscheck CSV is empty.")
        required = {
            "gsc_id", "is_lettered_addition", "schuessler_k_tokens",
            "wikiversity_cgsr_present", "agreement_status",
        }
        actual = set(rows[0].keys())
        missing = required - actual
        self.assertFalse(missing, msg=f"Wikiversity crosscheck CSV missing columns: {missing}")

    def test_bs_active_pairs_have_crosscheck_rows(self) -> None:
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        if not csv_path.exists():
            self.skipTest("Wikiversity crosscheck CSV not yet generated.")
        with csv_path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        ids_in_csv = {r["gsc_id"] for r in rows}
        active_bs = ["04-26", "04-29", "05-37", "27-20"]
        for gid in active_bs:
            self.assertIn(gid, ids_in_csv, msg=f"Active B&S pair {gid} not in crosscheck CSV")

    def test_27_20_wikiversity_head_is_not_蟲(self) -> None:
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        if not csv_path.exists():
            self.skipTest("Wikiversity crosscheck CSV not yet generated.")
        with csv_path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        row_27_20 = next((r for r in rows if r.get("gsc_id") == "27-20"), None)
        if row_27_20 is None:
            self.skipTest("27-20 not in crosscheck CSV.")
        # The Schuessler source head is 虫 (verified from pdftotext, p289)
        schuessler_head = row_27_20.get("schuessler_source_head", "")
        self.assertNotEqual(
            schuessler_head, "蟲",
            msg="27-20 schuessler_source_head must not be 蟲 (it should be 虫, verified from source)",
        )

    def test_wikiversity_only_ids_are_reported_not_silently_added(self) -> None:
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        if not csv_path.exists():
            self.skipTest("Wikiversity crosscheck CSV not yet generated.")
        report_path = ROOT / "reports/wikiversity_schuessler_crosscheck.md"
        if not report_path.exists():
            self.skipTest("Wikiversity crosscheck report not yet generated.")
        with csv_path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        wiki_only = [r for r in rows if r.get("agreement_status") == "wikiversity-only"]
        if not wiki_only:
            return
        report_text = report_path.read_text(encoding="utf-8")
        self.assertIn(
            "Wikiversity-only IDs",
            report_text,
            msg="Report must have a 'Wikiversity-only IDs' section",
        )
        if not self.csv_rows:
            return
        corrected_ids = {r["gsc_id"] for r in self.csv_rows if r.get("corrected_source_id") == "yes"}
        for r in wiki_only:
            self.assertNotIn(
                r["gsc_id"], corrected_ids,
                msg=f"Wikiversity-only ID {r['gsc_id']} must not be silently added to corrected source set",
            )

    # ------------------------------------------------------------------
    # Provenance: verification method is pdftotext-layout, not pdf-image
    # ------------------------------------------------------------------

    def test_overrides_have_verification_method_fields(self) -> None:
        """Every override entry must declare a verification_method."""
        if not self.overrides:
            self.skipTest("Overrides file not yet created.")
        missing = []
        for section in ("verified_source_ids", "verified_true_source_gaps"):
            for gid, info in (self.overrides.get(section) or {}).items():
                if not isinstance(info, dict) or "verification_method" not in info:
                    missing.append(f"{section}/{gid}")
        self.assertFalse(missing, msg=f"Override entries missing verification_method: {missing}")

    def test_14_01_is_pdf_image_verified(self) -> None:
        """14-01 was confirmed by PDF image inspection (p210) as '14-1 = K. 1039'.
        It must now be pdf-image verified, not merely inferred-from-sequence."""
        if not self.overrides:
            self.skipTest("Overrides file not yet created.")
        info = (self.overrides.get("verified_source_ids") or {}).get("14-01", {})
        method = info.get("verification_method", "")
        self.assertEqual(
            method, "pdf-image",
            msg=f"14-01 verification_method should be 'pdf-image' after image inspection, got '{method}'",
        )
        self.assertFalse(info.get("needs_image_check"), msg="14-01 needs_image_check must be false after image verification")
        # K token confirmed from image
        k_tokens = info.get("k_tokens", [])
        self.assertIn("1039", k_tokens, msg="14-01 k_tokens must include '1039' (confirmed from PDF image)")

    def test_pdf_image_verified_entries_are_legitimate(self) -> None:
        """Entries with verification_method=pdf-image have been confirmed by actual image inspection.
        The verified IDs are: 14-01, 17-04, 19-20, 31-13, 38-01 (original set),
        plus 32-11, 32-25, 32-27, 32-34, 32-35, 33-10 (Wikiversity crosscheck review)."""
        if not self.overrides:
            self.skipTest("Overrides file not yet created.")
        image_verified_ids = {
            "14-01", "17-04", "19-20", "31-13", "38-01",
            "32-11", "32-25", "32-27", "32-34", "32-35", "33-10",
        }
        claimed_image = {}
        for section in ("verified_source_ids", "verified_true_source_gaps"):
            for gid, info in (self.overrides.get(section) or {}).items():
                if isinstance(info, dict) and info.get("verification_method") == "pdf-image":
                    claimed_image[gid] = info
        # Ensure all claimed-image entries are in the approved set
        unexpected = set(claimed_image.keys()) - image_verified_ids
        self.assertFalse(
            unexpected,
            msg=f"Entries claim pdf-image verification but are not in the approved set: {unexpected}. "
                "Add to image_verified_ids in this test if you have genuinely inspected the page image.",
        )


    # ------------------------------------------------------------------
    # K-token comparison: base-level agreement
    # ------------------------------------------------------------------

    def test_bare_schuessler_token_agrees_at_base_level_with_wiki_subletters(self) -> None:
        """A bare Schuessler K token like '50' must agree at base level with
        Wikiversity '0050a; 0050b; 0050g', not show as k-token-disagreement."""
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        if not csv_path.exists():
            self.skipTest("Wikiversity crosscheck CSV not yet generated.")
        with csv_path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        row_01_02 = next((r for r in rows if r.get("gsc_id") == "01-02"), None)
        if row_01_02 is None:
            self.skipTest("01-02 not in crosscheck CSV.")
        status = row_01_02.get("agreement_status", "")
        self.assertNotEqual(
            status, "true-k-token-disagreement",
            msg=(
                f"01-02 status is '{status}' — bare token '50' vs '0050a;0050b;0050g' "
                "must not be classified as true-k-token-disagreement"
            ),
        )
        # It should agree at base level or exact level
        self.assertIn(
            status,
            {"exact-token-agrees", "base-token-agrees", "wikiversity-superset",
             "wikiversity-subset", "agrees", "schuessler-only"},
            msg=f"01-02 status '{status}' is not a positive-agreement status",
        )

    def test_04_29_schuessler_head_is_止_not_齒(self) -> None:
        """04-29 Schuessler source head is 止 (verified). Wikiversity first character
        should not override this."""
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        if not csv_path.exists():
            self.skipTest("Wikiversity crosscheck CSV not yet generated.")
        with csv_path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        row = next((r for r in rows if r.get("gsc_id") == "04-29"), None)
        if row is None:
            self.skipTest("04-29 not in crosscheck CSV.")
        sch_head = row.get("schuessler_source_head", "")
        if sch_head:  # only check if a source head is recorded
            self.assertEqual(
                sch_head, "止",
                msg=f"04-29 schuessler_source_head should be '止', got '{sch_head}'",
            )
        self.assertNotEqual(
            sch_head, "齒",
            msg="04-29 schuessler_source_head must not be 齒 (that is 04-26's head)",
        )

    def test_all_bs_active_pairs_have_crosscheck_rows(self) -> None:
        """All 13 active B&S GSC IDs must have rows in the Wikiversity crosscheck."""
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        if not csv_path.exists():
            self.skipTest("Wikiversity crosscheck CSV not yet generated.")
        with csv_path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        ids_in_csv = {r["gsc_id"] for r in rows}
        all_bs_ids = [
            "04-26", "04-29", "05-37", "13-74", "15-07", "27-20",
            "30-19", "30-20", "23-12", "25-13", "13-71", "16-36", "36-24",
        ]
        missing = [gid for gid in all_bs_ids if gid not in ids_in_csv]
        self.assertFalse(missing, msg=f"Active B&S IDs missing from crosscheck: {missing}")

    def test_wikiversity_resolved_ids_are_no_longer_needs_review(self) -> None:
        """19-20, 12-10A, 13-07A have all been resolved: 19-20 by PDF-image verification,
        12-10A and 13-07A by parser detection. None should remain as needs-pdf-image-review."""
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        if not csv_path.exists():
            self.skipTest("Wikiversity crosscheck CSV not yet generated.")
        with csv_path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        # 19-20 is now in corrected source set with K tokens 1238j; 1238k
        row_19_20 = next((r for r in rows if r.get("gsc_id") == "19-20"), None)
        if row_19_20:
            status = row_19_20.get("agreement_status", "")
            self.assertNotEqual(
                status, "needs-pdf-image-review",
                msg=f"19-20 was resolved by PDF-image inspection; must not be needs-pdf-image-review (got {status})",
            )
            self.assertNotEqual(
                status, "wikiversity-only",
                msg="19-20 is now in corrected Schuessler source; must not be wikiversity-only",
            )
        # 12-10A and 13-07A are now parser-detected lettered additions
        for gid in ("12-10A", "13-07A"):
            r = next((r for r in rows if r.get("gsc_id") == gid), None)
            if r:
                self.assertNotEqual(
                    r.get("agreement_status"), "wikiversity-only",
                    msg=f"{gid} is now parsed from Schuessler; it should not be wikiversity-only",
                )

    def test_fields_use_first_character_not_head_graph(self) -> None:
        """Crosscheck CSV must use 'first_character' language, not 'head_graph'."""
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        if not csv_path.exists():
            self.skipTest("Wikiversity crosscheck CSV not yet generated.")
        with csv_path.open(newline="", encoding="utf-8") as fh:
            reader = csv.DictReader(fh)
            columns = reader.fieldnames or []
        head_graph_cols = [c for c in columns if "head_graph" in c and "wikiversity" in c]
        self.assertFalse(
            head_graph_cols,
            msg=f"Crosscheck CSV has wikiversity head_graph columns (should be first_character): {head_graph_cols}",
        )
        first_char_cols = [c for c in columns if "first_character" in c]
        self.assertTrue(
            first_char_cols,
            msg="Crosscheck CSV should have 'first_character' columns for Wikiversity character data",
        )


    # ------------------------------------------------------------------
    # K-token expansion edge cases
    # ------------------------------------------------------------------

    def test_compact_k_token_expansion_edge_cases(self) -> None:
        """Test that K-token expansion handles edge cases correctly."""
        import sys
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "build_coverage_model",
            ROOT / "scripts" / "build_coverage_model.py",
        )
        bcm = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bcm)

        # Consecutive letters expand (jk: j→k)
        tokens, has_range = bcm.expand_k_token_blob("1238jk")
        self.assertEqual(tokens, ["1238j", "1238k"])
        self.assertTrue(has_range)

        # Another consecutive pair (mn)
        tokens, has_range = bcm.expand_k_token_blob("1070mn")
        self.assertEqual(tokens, ["1070m", "1070n"])
        self.assertTrue(has_range)

        # Non-consecutive letters do NOT auto-expand (j and l differ by 2)
        tokens, has_range = bcm.expand_k_token_blob("1238jl")
        self.assertEqual(len(tokens), 1, msg="Non-consecutive 'jl' should not expand into two tokens")

        # Explicit hyphen range still works
        tokens, _ = bcm.expand_k_token_blob("1070m-n")
        self.assertEqual(tokens, ["1070m", "1070n"])

        # Single letter suffix — no expansion
        tokens, _ = bcm.expand_k_token_blob("1238j")
        self.assertEqual(tokens, ["1238j"])

        # Bare digits — no suffix
        tokens, _ = bcm.expand_k_token_blob("50")
        self.assertEqual(tokens, ["50"])

        # ij compact range (consecutive: i=105, j=106)
        tokens, has_range = bcm.expand_k_token_blob("1251ij")
        self.assertEqual(tokens, ["1251i", "1251j"])
        self.assertTrue(has_range)

    def test_ocr_mid_token_l_to_1_normalization(self) -> None:
        """_normalize_k_blob_ocr must fix mid-token l between a digit run and a letter."""
        import importlib.util
        spec = importlib.util.spec_from_file_location(
            "build_coverage_model",
            ROOT / "scripts" / "build_coverage_model.py",
        )
        bcm = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(bcm)

        # 32-11 case: '125lf' → '1251f'
        self.assertEqual(bcm._normalize_k_blob_ocr("125lf"), "1251f")
        # 32-27 case: '125lij' → '1251ij'
        self.assertEqual(bcm._normalize_k_blob_ocr("125lij"), "1251ij")
        # Leading l still repaired: 'l251f' → '1251f'
        self.assertEqual(bcm._normalize_k_blob_ocr("l251f"), "1251f")
        # Trailing digit (no following letter) — mid-token rule must NOT fire on trailing l→1
        # e.g. '12511' (the 32-25 OCR case) must NOT be touched by the mid-token rule
        # (it's handled by k_token_corrections override instead)
        self.assertEqual(bcm._normalize_k_blob_ocr("12511"), "12511")

    def test_32_11_and_32_27_k_tokens_corrected_by_parser(self) -> None:
        """After the mid-token OCR fix, 32-11 should have k_tokens=['1251f'] and
        32-27 should have k_tokens=['1251i','1251j'] in the crosscheck CSV."""
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        if not csv_path.exists():
            self.skipTest("Wikiversity crosscheck CSV not yet generated.")
        with csv_path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        for gid, expected_status in [("32-11", None), ("32-27", None)]:
            row = next((r for r in rows if r.get("gsc_id") == gid), None)
            if row is None:
                self.skipTest(f"{gid} not in crosscheck CSV.")
            status = row.get("agreement_status", "")
            self.assertNotEqual(
                status, "true-k-token-disagreement",
                msg=f"{gid} status is '{status}' — should be resolved after OCR fix, not still disagreeing",
            )

    def test_32_35_and_33_10_are_wikiversity_digit_swap_typos(self) -> None:
        """32-35 and 33-10 were initially classified as genuine K-token disagreements.
        Further investigation confirmed these are Wikiversity CGSR digit-swap typos:
        - 32-35: Schuessler K.383; Wikiversity CGSR has K.363 (3↔6 typo). Karlgren
          page heading K.0383 contains the same characters as 32-35 — confirming Schuessler.
        - 33-10: Schuessler K.449; Wikiversity CGSR has K.499 (4↔9 typo). Karlgren
          page heading K.0449 contains the same characters as 33-10 — confirming Schuessler.
        Both must now show 'wikiversity-cgsr-digit-swap-typo', not 'true-k-token-disagreement'.
        """
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        if not csv_path.exists():
            self.skipTest("Wikiversity crosscheck CSV not yet generated.")
        with csv_path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        for gid in ("32-35", "33-10"):
            row = next((r for r in rows if r.get("gsc_id") == gid), None)
            if row is None:
                self.skipTest(f"{gid} not in crosscheck CSV.")
            status = row.get("agreement_status", "")
            self.assertEqual(
                status, "wikiversity-cgsr-digit-swap-typo",
                msg=f"{gid} status is '{status}' — expected 'wikiversity-cgsr-digit-swap-typo' "
                    "(Wikiversity CGSR has a digit-swap typo; Schuessler confirmed correct from PDF image + Karlgren heading)",
            )
            self.assertNotEqual(
                status, "true-k-token-disagreement",
                msg=f"{gid} must no longer be classified as a genuine disagreement",
            )

    def test_zero_true_k_token_disagreements_after_all_reviews(self) -> None:
        """After OCR repair and Wikiversity-typo identification, there should be
        zero true-k-token-disagreement rows in the crosscheck."""
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        if not csv_path.exists():
            self.skipTest("Wikiversity crosscheck CSV not yet generated.")
        with csv_path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        genuine = [r for r in rows if r.get("agreement_status") == "true-k-token-disagreement"]
        self.assertFalse(
            genuine,
            msg=f"Expected 0 true-k-token-disagreement rows; got: {[r['gsc_id'] for r in genuine]}",
        )


if __name__ == "__main__":
    unittest.main()
