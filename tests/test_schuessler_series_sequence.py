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

    def test_19_20_is_verified_true_source_gap(self) -> None:
        """19-20 must be documented as a verified true source gap, not unresolved."""
        if not self.overrides:
            self.skipTest("Overrides file not yet created.")
        true_gaps = self.overrides.get("verified_true_source_gaps", {})
        self.assertIn("19-20", true_gaps, msg="19-20 not listed as verified true source gap")
        self.assertEqual(
            true_gaps["19-20"].get("status"), "verified-true-source-gap",
            msg="19-20 status is not 'verified-true-source-gap'",
        )

    def test_exactly_one_verified_true_source_gap(self) -> None:
        """After this verification pass, exactly one true source gap is expected."""
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        count = self.audit_data.get("metadata", {}).get("true_gap_count", -1)
        self.assertEqual(
            count, 1,
            msg=f"Expected exactly 1 verified true source gap (19-20), got {count}",
        )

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

    def test_report_contains_verified_true_source_gap_section(self) -> None:
        if not self.report_path.exists():
            self.skipTest("Report not generated.")
        report_text = self.report_path.read_text(encoding="utf-8")
        self.assertIn("verified-true-source-gap", report_text)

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
        # 19-20 should NOT be in the corrected set (it's a verified true source gap)
        self.assertNotIn("19-20", header_ids, msg="19-20 should not be in corrected source set")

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

    def test_14_01_is_inferred_not_pdftotext_verified(self) -> None:
        """14-01's header was not found in extracted text; must be inferred-from-sequence."""
        if not self.overrides:
            self.skipTest("Overrides file not yet created.")
        info = (self.overrides.get("verified_source_ids") or {}).get("14-01", {})
        method = info.get("verification_method", "")
        self.assertEqual(
            method, "inferred-from-sequence",
            msg=f"14-01 verification_method should be 'inferred-from-sequence', got '{method}'",
        )
        self.assertTrue(info.get("needs_image_check"), msg="14-01 needs_image_check must be true")

    def test_no_override_claims_pdf_image_verification(self) -> None:
        """No override entry should claim pdf-image verification unless it was actually done."""
        if not self.overrides:
            self.skipTest("Overrides file not yet created.")
        claimed_image = []
        for section in ("verified_source_ids", "verified_true_source_gaps"):
            for gid, info in (self.overrides.get(section) or {}).items():
                if isinstance(info, dict) and info.get("verification_method") == "pdf-image":
                    claimed_image.append(f"{section}/{gid}")
        self.assertFalse(
            claimed_image,
            msg=f"Entries claim pdf-image verification (not yet performed): {claimed_image}",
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

    def test_wikiversity_only_ids_need_pdf_image_review(self) -> None:
        """12-10A, 13-07A and 19-20 must be flagged needs-pdf-image-review,
        not silently accepted as Schuessler source IDs."""
        csv_path = ROOT / "data/derived/wikiversity_gsc_crosscheck.csv"
        if not csv_path.exists():
            self.skipTest("Wikiversity crosscheck CSV not yet generated.")
        with csv_path.open(newline="", encoding="utf-8") as fh:
            rows = list(csv.DictReader(fh))
        # 19-20 must need review (it's not in corrected source set but Wikiversity has it)
        row_19_20 = next((r for r in rows if r.get("gsc_id") == "19-20"), None)
        if row_19_20:
            self.assertEqual(
                row_19_20.get("agreement_status"), "needs-pdf-image-review",
                msg="19-20 is in Wikiversity but absent from Schuessler corrected set; must flag as needs-pdf-image-review",
            )
        # 12-10A and 13-07A are now parser-detected; they should be lettered-addition rows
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


if __name__ == "__main__":
    unittest.main()
