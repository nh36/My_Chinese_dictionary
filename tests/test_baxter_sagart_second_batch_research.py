from __future__ import annotations

import json
import re
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]


class BaxterSagartSecondBatchResearchTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls) -> None:
        cls.overrides_path = ROOT / "data/baxter_sagart/rendering_overrides.json"
        cls.crosswalk_path = ROOT / "data/baxter_sagart/series_crosswalk_draft.json"
        cls.research_report_path = ROOT / "reports/baxter_sagart_second_batch_research.md"
        cls.research_report = cls.research_report_path.read_text(encoding="utf-8")
        cls.overrides = json.loads(cls.overrides_path.read_text(encoding="utf-8"))
        cls.crosswalk = json.loads(cls.crosswalk_path.read_text(encoding="utf-8"))
        cls.expected_second_batch_cases = {
            "draft-bs-gsr-0167": ("23-12", ("25-13",)),
            "draft-bs-gsr-1149": ("16-22", ("16-33",)),
            "draft-bs-gsr-1154": ("13-71", ("16-36", "36-24")),
            "draft-bs-gsr-0013": ("16-27", ("19-22",)),
        }
        cls.summary_rows = cls._parse_summary_rows(cls.research_report)
        cls.queue_text = cls._extract_queue_section(cls.research_report)

    @staticmethod
    def _parse_summary_rows(report_text: str) -> dict[str, dict[str, str]]:
        rows: dict[str, dict[str, str]] = {}
        for line in report_text.splitlines():
            if not line.startswith("| `draft-bs-gsr-"):
                continue
            parts = [part.strip() for part in line.split("|")[1:-1]]
            if len(parts) != 9:
                continue
            case_id = parts[0].strip("`")
            rows[case_id] = {
                "primary": parts[1].strip("`"),
                "secondary": parts[2].strip("`"),
                "heads": parts[3].strip("`"),
                "roots": parts[4].strip("`"),
                "secondary_root_metadata_complete": parts[5],
                "recommendation": parts[6].strip("`"),
                "schuessler_locator": parts[7],
                "baxter_locator": parts[8],
            }
        return rows

    @staticmethod
    def _extract_queue_section(report_text: str) -> str:
        match = re.search(
            r"## Second-batch rendering review queue \(do not activate yet\)\n(?P<body>[\s\S]+)$",
            report_text,
        )
        return match.group("body") if match else ""

    def test_rendering_overrides_remain_exactly_four(self) -> None:
        self.assertEqual(len(self.overrides.get("merges", [])), 4)

    def test_second_batch_research_cases_are_not_active_in_rendering_overrides(self) -> None:
        active_pairs = {
            (
                merge["primary_gsc_id"],
                tuple(sorted(merge.get("secondary_gsc_ids", []))),
            )
            for merge in self.overrides.get("merges", [])
        }
        for _, (primary, secondaries) in self.expected_second_batch_cases.items():
            self.assertNotIn((primary, tuple(sorted(secondaries))), active_pairs)

    def test_research_report_contains_all_four_cases(self) -> None:
        self.assertTrue(self.research_report_path.exists())
        for case_id in self.expected_second_batch_cases:
            self.assertIn(case_id, self.research_report)
        self.assertEqual(set(self.summary_rows), set(self.expected_second_batch_cases))

    def test_ready_for_rendering_cases_include_schuessler_and_baxter_locators(self) -> None:
        ready_cases = [
            row for row in self.summary_rows.values() if row["recommendation"] == "ready-for-rendering-review"
        ]
        self.assertTrue(ready_cases)
        for row in ready_cases:
            self.assertTrue(row["schuessler_locator"].strip())
            self.assertTrue(row["baxter_locator"].strip())
            self.assertNotIn("not found", row["schuessler_locator"].lower())
            self.assertNotIn("not found", row["baxter_locator"].lower())

    def test_cases_with_incomplete_secondary_root_metadata_are_not_ready(self) -> None:
        for case_id, row in self.summary_rows.items():
            if row["secondary_root_metadata_complete"].lower().startswith("no"):
                self.assertNotEqual(
                    row["recommendation"],
                    "ready-for-rendering-review",
                    msg=f"{case_id} cannot be ready with incomplete secondary root metadata.",
                )

    def test_draft_public_notes_avoid_forbidden_phrases(self) -> None:
        forbidden = [
            "pilot",
            "this material",
            "this book",
            "the present entry",
            "confirmed",
            "proven",
        ]
        lowered = self.research_report.lower()
        for phrase in forbidden:
            self.assertNotIn(phrase, lowered)

    def test_root_changing_and_overlap_cases_are_excluded_from_rendering_queue(self) -> None:
        blocked_case_ids = {
            dossier["bs_group_id"]
            for dossier in self.crosswalk.get("migration_dossiers", [])
            if dossier.get("recommended_action") in {"root-changing-review", "overlap-review"}
        }
        for case_id in blocked_case_ids:
            self.assertNotIn(case_id, self.queue_text)


if __name__ == "__main__":
    unittest.main()
