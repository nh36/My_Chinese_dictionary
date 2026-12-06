from __future__ import annotations

import hashlib
import json
import subprocess
import sys
import tempfile
import unittest
from collections import Counter
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import build_baxter_sagart_crosswalk  # noqa: E402


class BuildBaxterSagartCrosswalkUnitTests(unittest.TestCase):
    def test_note_merges_can_use_effective_records_without_snapshot_directory(self) -> None:
        records = [{"id": "18-03", "normalized_notes": [{"text": "Baxter & Sagart combine Schuessler's 07-33 and 18-03."}]}]
        with tempfile.TemporaryDirectory() as tmp:
            merges, notes = build_baxter_sagart_crosswalk.load_note_merges(Path(tmp), records)
        self.assertEqual(merges[0]["member_gsc_ids"], ["07-33", "18-03"])
        self.assertIn("18-03", notes)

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
            "dossier_summary": {
                "connected_component_count": 1,
                "overlap_member_count": 0,
                "safe_pilot_count": 1,
            },
            "external_references": [
                {"url": "https://example.test/a", "retrieved_at": "2026-07-02T00:00:00+00:00"},
            ],
            "local_baxter_sagart_sources": [],
            "wikiversity_wikibooks_assessment": "lists only",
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
                "evidence_types": ["repo-internal-current-root"],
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
                "evidence_types": ["repo-internal-current-root"],
            },
        ]
        summary_by_id = {
            "01-01": {"head_character": "古", "current_root": "ka"},
            "01-02": {"head_character": "鼓", "current_root": "ka"},
            "01-03": {"head_character": "股", "current_root": "ku"},
        }
        components = [
            {
                "component_id": "cc-0001",
                "member_gsc_ids": ["01-02", "01-03"],
                "source_group_ids": ["draft-bs-gsr-0002"],
                "actions_represented": ["merge-under-primary"],
                "root_conflicts": ["01-02:ka", "01-03:ku"],
                "overlap_member_gsc_ids": [],
                "recommended_handling": "root-changing-review",
            }
        ]
        dossiers = [
            {
                "bs_group_id": "draft-bs-gsr-0002",
                "source_action": "merge-under-primary",
                "merge_changes_roots": True,
                "root_change_members": [{"gsc_id": "01-03", "current_root": "ku"}],
                "current_root_by_member": {"01-02": "ka", "01-03": "ku"},
                "primary_gsc_id": "01-02",
                "subscript_numbering_impact_estimate": 1,
                "recommended_action": "root-changing-review",
                "member_gsc_ids": ["01-02", "01-03"],
                "graphic_argument_summary": "summary",
            }
        ]
        report = build_baxter_sagart_crosswalk.render_report(
            metadata=metadata,
            groups=groups,
            summary_by_id=summary_by_id,
            components=components,
            dossiers=dossiers,
        )
        self.assertIn("## Connected-component handling for merger/split proposals", report)
        self.assertIn("## Cases where current root transcription would change", report)
        self.assertIn("## Safe pilot cases selected for first migration pass", report)


class BuildBaxterSagartCrosswalkArtifactTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.crosswalk_path = ROOT / "data/baxter_sagart/series_crosswalk_draft.json"
        cls.report_path = ROOT / "reports/baxter_sagart_series_crosswalk.md"
        cls.dossier_report_path = ROOT / "reports/baxter_sagart_migration_dossiers.md"
        cls.safe_pilot_report_path = ROOT / "reports/baxter_sagart_safe_pilot_research.md"
        cls.payload = json.loads(cls.crosswalk_path.read_text(encoding="utf-8"))
        cls.report_text = cls.report_path.read_text(encoding="utf-8")
        cls.dossier_report_text = cls.dossier_report_path.read_text(encoding="utf-8")
        cls.safe_pilot_report_text = cls.safe_pilot_report_path.read_text(encoding="utf-8")
        cls.groups = cls.payload["groups"]
        cls.dossiers = cls.payload["migration_dossiers"]

    def test_crosswalk_json_is_nonempty_and_valid(self) -> None:
        self.assertTrue(self.crosswalk_path.exists())
        self.assertGreater(self.crosswalk_path.stat().st_size, 1000)
        self.assertIsInstance(self.payload, dict)
        self.assertIn("groups", self.payload)
        self.assertIn("migration_dossiers", self.payload)
        self.assertIn("connected_components", self.payload)

    def test_crosswalk_report_is_consistent_with_summary_counts(self) -> None:
        summary = self.payload["summary"]
        dossier_summary = self.payload["dossier_summary"]
        self.assertIn(
            f"Proposed exact matches (`keep-as-schussler`): {summary['exact_match_count']}",
            self.report_text,
        )
        self.assertIn(
            f"Proposed mergers (`merge-under-primary`): {summary['merge_count']}",
            self.report_text,
        )
        self.assertIn(
            f"Proposed splits (`split-schussler-series`): {summary['split_count']}",
            self.report_text,
        )
        self.assertIn(
            f"Connected components across merger/split proposals: {dossier_summary['connected_component_count']}",
            self.report_text,
        )

    def test_every_merge_and_split_proposal_has_a_dossier(self) -> None:
        proposal_ids = {
            group["bs_group_id"]
            for group in self.groups
            if group["action"] in {"merge-under-primary", "split-schussler-series"}
        }
        dossier_ids = {dossier["bs_group_id"] for dossier in self.dossiers}
        self.assertEqual(proposal_ids, dossier_ids)
        for group_id in proposal_ids:
            self.assertIn(f"### {group_id} (", self.dossier_report_text)

    def test_connected_components_capture_known_overlaps(self) -> None:
        proposals = [
            group
            for group in self.groups
            if group["action"] in {"merge-under-primary", "split-schussler-series"}
        ]
        def actions_for_member(member: str) -> set[str]:
            return {group["action"] for group in proposals if member in group["member_gsc_ids"]}

        def proposal_count_for_member(member: str) -> int:
            return sum(1 for group in proposals if member in group["member_gsc_ids"])

        self.assertGreaterEqual(proposal_count_for_member("07-33"), 2)
        self.assertEqual(actions_for_member("07-33"), {"merge-under-primary"})
        self.assertGreaterEqual(proposal_count_for_member("16-08"), 2)
        self.assertEqual(actions_for_member("16-08"), {"merge-under-primary", "split-schussler-series"})
        self.assertGreaterEqual(proposal_count_for_member("26-16"), 2)
        self.assertEqual(actions_for_member("26-16"), {"merge-under-primary", "split-schussler-series"})

    def test_root_changing_cases_are_not_marked_safe_pilot_merge(self) -> None:
        for dossier in self.dossiers:
            if dossier["merge_changes_roots"]:
                self.assertNotEqual(dossier["recommended_action"], "safe-pilot-merge")
                self.assertNotIn(
                    dossier.get("safe_pilot_recommended_final_status", ""),
                    {"confirmed-safe-pilot", "provisional-safe-pilot"},
                )

    def test_split_candidates_not_treated_as_regular_merges(self) -> None:
        allowed_split_actions = {"split-review", "overlap-review", "human-review", "reject-crosswalk-artifact"}
        for dossier in self.dossiers:
            if dossier["source_action"] == "split-schussler-series":
                self.assertIn(dossier["recommended_action"], allowed_split_actions)
                self.assertNotEqual(dossier["recommended_action"], "safe-pilot-merge")

    def test_safe_pilot_candidates_have_zero_numbering_impact(self) -> None:
        safe_pilots = [dossier for dossier in self.dossiers if dossier["recommended_action"] == "safe-pilot-merge"]
        self.assertGreaterEqual(len(safe_pilots), 3)
        self.assertLessEqual(len(safe_pilots), 5)
        for dossier in safe_pilots:
            self.assertEqual(dossier["source_action"], "merge-under-primary")
            self.assertFalse(bool(dossier["merge_changes_roots"]))
            self.assertEqual(dossier["subscript_numbering_impact_estimate"], 0)

    def test_safe_pilot_candidates_have_research_and_strong_evidence(self) -> None:
        weak_cluster_types = {"bs-gsr-base-cluster", "baxter-sagart-database", "online-reference", "manual-review-needed"}
        safe_pilots = [dossier for dossier in self.dossiers if dossier["recommended_action"] == "safe-pilot-merge"]
        self.assertTrue(safe_pilots)
        for dossier in safe_pilots:
            self.assertTrue(dossier["graphic_argument_summary"].strip())
            self.assertTrue(
                any(evidence in build_baxter_sagart_crosswalk.STRONG_EVIDENCE_TYPES for evidence in dossier["evidence_types"])
            )
            self.assertFalse(set(dossier["evidence_types"]).issubset(weak_cluster_types))

    def test_safe_pilot_report_contains_all_four_cases(self) -> None:
        self.assertTrue(self.safe_pilot_report_path.exists())
        for case in ["draft-bs-gsr-0961", "draft-bs-gsr-1062", "draft-bs-gsr-1009", "draft-bs-gsr-0503"]:
            self.assertIn(case, self.safe_pilot_report_text)

    def test_provisional_or_confirmed_safe_cases_have_structured_evidence_fields(self) -> None:
        pilot_cases = [
            dossier
            for dossier in self.dossiers
            if frozenset(dossier["member_gsc_ids"]) in build_baxter_sagart_crosswalk.SAFE_PILOT_MEMBER_SETS
        ]
        self.assertEqual(len(pilot_cases), 4)
        for dossier in pilot_cases:
            status = dossier.get("safe_pilot_recommended_final_status", "")
            if status not in {"provisional-safe-pilot", "confirmed-safe-pilot"}:
                continue
            self.assertTrue(dossier.get("graphic_evidence"))
            self.assertTrue(dossier.get("phonological_evidence"))
            self.assertTrue(dossier.get("editorial_evidence"))
            self.assertTrue(str(dossier.get("draft_dictionary_note", "")).strip())

    def test_confirmed_safe_cases_require_more_than_generic_clustering(self) -> None:
        weak_cluster_types = {"bs-gsr-base-cluster", "baxter-sagart-database", "online-reference", "manual-review-needed"}
        confirmed = [
            dossier
            for dossier in self.dossiers
            if dossier.get("safe_pilot_recommended_final_status") == "confirmed-safe-pilot"
        ]
        for dossier in confirmed:
            self.assertFalse(set(dossier["evidence_types"]).issubset(weak_cluster_types))
            self.assertTrue(str(dossier.get("baxter_sagart_locator", "")).strip())
            self.assertTrue(str(dossier.get("schuessler_placement_rationale", "")).strip())

    def test_every_pilot_case_has_draft_dictionary_note(self) -> None:
        pilot_cases = [
            dossier
            for dossier in self.dossiers
            if frozenset(dossier["member_gsc_ids"]) in build_baxter_sagart_crosswalk.SAFE_PILOT_MEMBER_SETS
        ]
        self.assertEqual(len(pilot_cases), 4)
        for dossier in pilot_cases:
            self.assertTrue(str(dossier.get("draft_dictionary_note", "")).strip())

    def test_safe_pilot_research_report_keeps_four_cases_provisional(self) -> None:
        for case in ["draft-bs-gsr-0961", "draft-bs-gsr-1062", "draft-bs-gsr-1009", "draft-bs-gsr-0503"]:
            self.assertIn(case, self.safe_pilot_report_text)
        self.assertGreaterEqual(self.safe_pilot_report_text.count("`provisional-safe-pilot`"), 4)
        self.assertNotIn("`confirmed-safe-pilot`", self.safe_pilot_report_text)

    def test_online_discussion_only_cases_are_not_safe_pilot(self) -> None:
        for dossier in self.dossiers:
            if set(dossier["evidence_types"]) == {"online-discussion"}:
                self.assertNotEqual(dossier["recommended_action"], "safe-pilot-merge")

    def test_review_pass_script_does_not_change_generated_dictionary(self) -> None:
        rendered_path = ROOT / "build/generated_curated_series_sample.tex"
        self.assertTrue(rendered_path.exists())
        before_hash = hashlib.sha256(rendered_path.read_bytes()).hexdigest()
        with tempfile.TemporaryDirectory() as tmpdir:
            tmp = Path(tmpdir)
            subprocess.run(
                [
                    sys.executable,
                    str(ROOT / "scripts/build_baxter_sagart_crosswalk.py"),
                    "--out-json",
                    str(tmp / "crosswalk.json"),
                    "--out-report",
                    str(tmp / "crosswalk.md"),
                    "--out-dossier-report",
                    str(tmp / "dossiers.md"),
                    "--out-safe-pilot-report",
                    str(tmp / "safe-pilot.md"),
                ],
                check=True,
                cwd=ROOT,
            )
        after_hash = hashlib.sha256(rendered_path.read_bytes()).hexdigest()
        self.assertEqual(before_hash, after_hash)


if __name__ == "__main__":
    unittest.main()
