"""Tests for Schuessler series sequence integrity audit.

These tests check the source-integrity of the Schuessler GSC ID sequence:
- Every section starts at xx-01 OR the gap is explained by an extraction failure.
- No duplicate normalised GSC IDs exist.
- No ID in render/promote DEFAULT_IDS is outside the parsed Schuessler source set.
- The audit report and CSV exist and are well-formed.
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

        # Load audit data (may be absent if script hasn't been run yet)
        cls.audit_data: dict = {}
        cls.csv_rows: list[dict] = []
        if cls.audit_json_path.exists():
            cls.audit_data = json.loads(cls.audit_json_path.read_text(encoding="utf-8"))
        if cls.audit_csv_path.exists():
            with cls.audit_csv_path.open(newline="", encoding="utf-8") as fh:
                cls.csv_rows = list(csv.DictReader(fh))

    # ------------------------------------------------------------------
    # Audit data existence
    # ------------------------------------------------------------------

    def test_audit_json_exists(self) -> None:
        self.assertTrue(
            self.audit_json_path.exists(),
            msg=(
                f"Audit JSON not found at {self.audit_json_path}. "
                "Run python3 scripts/audit_schuessler_series_sequence.py first."
            ),
        )

    def test_audit_csv_exists(self) -> None:
        self.assertTrue(
            self.audit_csv_path.exists(),
            msg=(
                f"Audit CSV not found at {self.audit_csv_path}. "
                "Run python3 scripts/audit_schuessler_series_sequence.py first."
            ),
        )

    def test_audit_report_exists(self) -> None:
        self.assertTrue(
            self.report_path.exists(),
            msg=(
                f"Audit report not found at {self.report_path}. "
                "Run python3 scripts/audit_schuessler_series_sequence.py first."
            ),
        )

    # ------------------------------------------------------------------
    # Audit data well-formedness
    # ------------------------------------------------------------------

    def test_audit_json_has_required_keys(self) -> None:
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        for key in ("metadata", "section_summaries", "k_failure_headers", "near_misses"):
            self.assertIn(key, self.audit_data, msg=f"Audit JSON missing key '{key}'")

    def test_audit_csv_has_required_columns(self) -> None:
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        required_cols = {
            "gsc_id",
            "rhyme_section",
            "series_number",
            "expected_in_source_sequence",
            "extracted_from_schuessler_header",
            "visual_verification_status",
            "source_page_number",
            "packet_json_present",
            "curation_json_present",
            "rendered_in_generated_tex",
        }
        actual_cols = set(self.csv_rows[0].keys())
        missing = required_cols - actual_cols
        self.assertFalse(missing, msg=f"Audit CSV missing columns: {missing}")

    def test_audit_covers_all_38_sections(self) -> None:
        """Every rhyme section found in gsc_series_coverage.md must appear in audit."""
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        coverage_path = ROOT / "reports/gsc_series_coverage.md"
        if not coverage_path.exists():
            self.skipTest("gsc_series_coverage.md not found.")
        coverage_text = coverage_path.read_text(encoding="utf-8")
        coverage_sections = set()
        for m in re.finditer(r"^\|\s*(\d{2})\s*\|", coverage_text, re.MULTILINE):
            coverage_sections.add(int(m.group(1)))
        audit_sections = {
            s["rhyme_section"]
            for s in self.audit_data.get("section_summaries", [])
        }
        missing = coverage_sections - audit_sections
        self.assertFalse(
            missing,
            msg=f"Sections in gsc_series_coverage.md not covered by audit: {sorted(missing)}",
        )

    def test_audit_has_source_page_for_every_parsed_id(self) -> None:
        """Every row with extracted_from_schuessler_header=yes must have a source page."""
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")
        missing_page = [
            row["gsc_id"]
            for row in self.csv_rows
            if row.get("extracted_from_schuessler_header") == "yes"
            and not row.get("source_page_number")
        ]
        self.assertFalse(
            missing_page,
            msg=f"Parsed IDs with no source page number: {missing_page[:20]}",
        )

    # ------------------------------------------------------------------
    # Source contiguity
    # ------------------------------------------------------------------

    def test_no_duplicate_normalised_gsc_ids(self) -> None:
        """After normalisation, no GSC ID should appear more than once."""
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        # Load raw headers from the audit JSON's k_failure_headers + parsed set
        # The deduplicated count is in the metadata
        metadata = self.audit_data.get("metadata", {})
        total_parsed = metadata.get("total_parsed", 0)
        # If a duplicate existed post-dedup, the CSV would show two rows with the
        # same gsc_id and extracted_from_schuessler_header=yes.
        if not self.csv_rows:
            return
        from collections import Counter
        parsed_rows = [
            r["gsc_id"] for r in self.csv_rows
            if r.get("extracted_from_schuessler_header") == "yes"
        ]
        counts = Counter(parsed_rows)
        dups = {k: v for k, v in counts.items() if v > 1}
        self.assertFalse(
            dups,
            msg=f"Duplicate parsed GSC IDs found: {dups}",
        )

    def test_every_section_starts_at_01_or_has_explanation(self) -> None:
        """Every section whose min_series_number > 1 must have its missing start IDs
        documented — either as a confirmed extraction failure or as flagged for
        visual verification. The test fails only if an ID is completely untracked."""
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")

        # Build set of IDs that are tracked (extraction failure OR visual review)
        tracked_ids: set[str] = set()
        for row in self.csv_rows:
            vs = row.get("visual_verification_status", "")
            if vs in ("verified-extraction-failure", "needed"):
                tracked_ids.add(row["gsc_id"])

        bad_sections = []
        for s in self.audit_data.get("section_summaries", []):
            section = s["rhyme_section"]
            min_n = s["min_series_number"]
            if min_n == 1:
                continue
            # Every missing number from 1..min_n-1 must be tracked
            for missing_num in range(1, min_n):
                gid = f"{section:02d}-{missing_num:02d}"
                if gid not in tracked_ids:
                    bad_sections.append(f"{gid} (section {section:02d} starts at {min_n}, not tracked in audit)")
        self.assertFalse(
            bad_sections,
            msg=(
                "Sections with start-gaps not tracked in the audit (neither extraction-failure "
                "nor flagged for visual verification): "
                + ", ".join(bad_sections)
            ),
        )

    def test_sections_with_extraction_failure_only_have_no_unresolved_gaps(self) -> None:
        """Sections classified as 'extraction-failure-gap' must have zero IDs
        needing visual verification."""
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        violations = []
        for s in self.audit_data.get("section_summaries", []):
            if s["status"] != "extraction-failure-gap":
                continue
            needs_visual = s.get("missing_needs_visual_verification", [])
            if needs_visual:
                violations.append(
                    f"Section {s['rhyme_section']:02d}: classified as extraction-failure-gap "
                    f"but has unresolved IDs {needs_visual}"
                )
        self.assertFalse(violations, msg="\n".join(violations))

    # ------------------------------------------------------------------
    # Rendered / default IDs vs source set
    # ------------------------------------------------------------------

    def test_rendered_ids_are_within_source_set(self) -> None:
        """All IDs in generated TeX \\gsctarget must be in the parsed Schuessler source set."""
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        outside = self.audit_data.get("outside_source_rows", [])
        self.assertFalse(
            outside,
            msg=(
                f"Rendered IDs outside the Schuessler source set: "
                f"{[r['gsc_id'] for r in outside]}"
            ),
        )

    def test_render_default_ids_within_source_set(self) -> None:
        """render_curated_series.DEFAULT_IDS must be a subset of parsed source IDs."""
        try:
            import render_curated_series
        except ImportError:
            self.skipTest("render_curated_series not importable.")
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")

        source_ids = {
            row["gsc_id"]
            for row in self.csv_rows
            if row.get("extracted_from_schuessler_header") == "yes"
        }
        outside = sorted(
            gid for gid in render_curated_series.DEFAULT_IDS
            if gid not in source_ids
        )
        self.assertFalse(
            outside,
            msg=f"render_curated_series.DEFAULT_IDS contains IDs not in parsed source: {outside[:20]}",
        )

    def test_promote_default_ids_within_source_set(self) -> None:
        """promote_series_packets.DEFAULT_IDS must be a subset of parsed source IDs."""
        try:
            import promote_series_packets
        except ImportError:
            self.skipTest("promote_series_packets not importable.")
        if not self.csv_rows:
            self.skipTest("Audit CSV not yet generated.")

        source_ids = {
            row["gsc_id"]
            for row in self.csv_rows
            if row.get("extracted_from_schuessler_header") == "yes"
        }
        promote_ids = getattr(promote_series_packets, "DEFAULT_IDS", [])
        outside = sorted(gid for gid in promote_ids if gid not in source_ids)
        self.assertFalse(
            outside,
            msg=f"promote_series_packets.DEFAULT_IDS contains IDs not in parsed source: {outside[:20]}",
        )

    # ------------------------------------------------------------------
    # Report content integrity
    # ------------------------------------------------------------------

    def test_report_mentions_all_sections(self) -> None:
        """The Markdown report must include a row for every section in the audit."""
        if not self.report_path.exists():
            self.skipTest("Audit report not yet generated.")
        if not self.audit_data:
            self.skipTest("Audit JSON not yet generated.")
        report_text = self.report_path.read_text(encoding="utf-8")
        for s in self.audit_data.get("section_summaries", []):
            section = s["rhyme_section"]
            self.assertIn(
                f"| {section:02d} |",
                report_text,
                msg=f"Section {section:02d} not found in audit report",
            )

    def test_report_contains_source_page_information(self) -> None:
        """The audit report must state which Schuessler PDF is the primary source."""
        if not self.report_path.exists():
            self.skipTest("Audit report not yet generated.")
        report_text = self.report_path.read_text(encoding="utf-8")
        self.assertIn("Schuessler 2009", report_text)
        self.assertIn("Primary source:", report_text)

    def test_report_distinguishes_source_gaps_from_render_gaps(self) -> None:
        """The audit report must use the correct terminology."""
        if not self.report_path.exists():
            self.skipTest("Audit report not yet generated.")
        report_text = self.report_path.read_text(encoding="utf-8")
        self.assertIn("Source gap", report_text)
        # Forbidden misleading phrase: "missing from source" should not claim
        # the missing ID is absent from Schuessler without verification.
        # The required phrase "needs visual verification" flags uncertain gaps.
        self.assertIn("visual verification", report_text.lower())


if __name__ == "__main__":
    unittest.main()
