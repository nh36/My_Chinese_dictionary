from __future__ import annotations

import sys
import unittest
from collections import Counter


ROOT = __import__("pathlib").Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_baxter_sagart_crosswalk  # noqa: E402


class BuildBaxterSagartCrosswalkTests(unittest.TestCase):
    def test_parse_schuessler_ids_from_text_extracts_and_normalizes(self) -> None:
        text = "Baxter & Sagart combine Schuessler's 7-33, 18-3, 18-10, and 18-17."
        self.assertEqual(
            build_baxter_sagart_crosswalk.parse_schuessler_ids_from_text(text),
            ["07-33", "18-03", "18-10", "18-17"],
        )

    def test_build_note_merge_groups_uses_sorted_primary(self) -> None:
        note_merges = [
            {
                "source_entry_id": "18-03",
                "text": "Baxter & Sagart combine Schuessler's 07-33, 18-03, 18-10, and 18-17.",
                "member_gsc_ids": ["18-10", "07-33", "18-03", "18-17"],
            }
        ]
        summary_by_id = {
            "07-33": {"id": "07-33", "head_character": "買", "current_root": "may"},
            "18-03": {"id": "18-03", "head_character": "羅", "current_root": "ray"},
            "18-10": {"id": "18-10", "head_character": "罹", "current_root": "ray"},
            "18-17": {"id": "18-17", "head_character": "羆", "current_root": "pay"},
        }
        groups = build_baxter_sagart_crosswalk.build_note_merge_groups(note_merges, summary_by_id)
        self.assertEqual(len(groups), 1)
        group = groups[0]
        self.assertEqual(group["primary_gsc_id"], "07-33")
        self.assertEqual(group["action"], "merge-under-primary")
        self.assertEqual(group["confidence"], "high")

    def test_build_dominant_base_groups_classifies_merge_and_keep(self) -> None:
        entry_summaries = [
            {
                "id": "02-05",
                "head_character": "𡭴",
                "current_root": "kak",
                "dominant_gsr_base": "0805",
                "dominant_gsr_share": 0.90,
                "bs_root_counts": {"kak": 9},
            },
            {
                "id": "02-25",
                "head_character": "睪",
                "current_root": "lak",
                "dominant_gsr_base": "0805",
                "dominant_gsr_share": 0.80,
                "bs_root_counts": {"lak": 8},
            },
            {
                "id": "03-20",
                "head_character": "央",
                "current_root": "ʔaṅ",
                "dominant_gsr_base": "0718",
                "dominant_gsr_share": 0.88,
                "bs_root_counts": {"ʔaṅ": 5},
            },
        ]
        groups, unmapped = build_baxter_sagart_crosswalk.build_dominant_base_groups(
            entry_summaries,
            bs_gsr_base_counts=Counter({"0805": 12, "0718": 9}),
            baxter_notes_by_entry={},
        )
        self.assertEqual(len(unmapped), 0)
        by_id = {group["bs_group_id"]: group for group in groups}
        self.assertEqual(by_id["draft-bs-gsr-0805"]["action"], "merge-under-primary")
        self.assertEqual(by_id["draft-bs-gsr-0805"]["confidence"], "high")
        self.assertEqual(by_id["draft-bs-gsr-0718"]["action"], "keep-as-schussler")

    def test_build_split_candidates_detects_mixed_gsr_bases(self) -> None:
        entry_summaries = [
            {
                "id": "12-12",
                "head_character": "X",
                "current_root": "tak",
                "gsr_base_counts": {"0700": 3, "0701": 2, "0702": 1},
            },
            {
                "id": "12-13",
                "head_character": "Y",
                "current_root": "tak",
                "gsr_base_counts": {"0705": 6},
            },
        ]
        split_groups = build_baxter_sagart_crosswalk.build_split_candidates(entry_summaries)
        self.assertEqual(len(split_groups), 1)
        self.assertEqual(split_groups[0]["primary_gsc_id"], "12-12")
        self.assertEqual(split_groups[0]["action"], "split-schussler-series")

    def test_render_report_includes_required_sections(self) -> None:
        metadata = {
            "generated_at": "2026-07-02T00:00:00+00:00",
            "summary": {
                "gsc_series_examined": 2,
                "exact_match_count": 1,
                "merge_count": 1,
                "split_count": 0,
                "needs_review_count": 0,
            },
            "external_references": [
                {"url": "https://example.test/a", "retrieved_at": "2026-07-02T00:00:00+00:00"},
            ],
        }
        groups = [
            {
                "bs_group_id": "draft-bs-gsr-0001",
                "primary_gsc_id": "01-01",
                "member_gsc_ids": ["01-01"],
                "nathan_root_proposal": "ka",
                "action": "keep-as-schussler",
                "confidence": "high",
                "evidence": [{"type": "repo-data"}],
                "notes": "ok",
            },
            {
                "bs_group_id": "draft-bs-gsr-0002",
                "primary_gsc_id": "01-02",
                "member_gsc_ids": ["01-02", "01-03"],
                "nathan_root_proposal": "ka",
                "action": "merge-under-primary",
                "confidence": "high",
                "evidence": [{"type": "repo-data"}],
                "notes": "merge",
            },
        ]
        summary_by_id = {
            "01-01": {"head_character": "古", "current_root": "ka"},
            "01-02": {"head_character": "鼓", "current_root": "ka"},
            "01-03": {"head_character": "股", "current_root": "ku"},
        }
        report = build_baxter_sagart_crosswalk.render_report(
            metadata=metadata,
            groups=groups,
            summary_by_id=summary_by_id,
        )
        self.assertIn("## High-confidence exact matches", report)
        self.assertIn("## High-confidence mergers", report)
        self.assertIn("## Cases where current root transcription would change", report)


if __name__ == "__main__":
    unittest.main()
