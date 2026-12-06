from __future__ import annotations

import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import audit_generated_nonlatin_semantics  # noqa: E402
import json  # noqa: E402


class AuditGeneratedNonLatinSemanticsTests(unittest.TestCase):
    def test_default_input_includes_effective_graph_identity(self) -> None:
        entries = audit_generated_nonlatin_semantics.load_entries(
            Path(audit_generated_nonlatin_semantics.DEFAULT_CURATION_DIR)
        )
        entry = next(item for item in entries if item["id"] == "14-14")
        self.assertIn("𧶠", json.dumps(entry, ensure_ascii=False))

    def test_classify_case_prefers_existing_variant(self) -> None:
        graph_lookup = {
            "虍": [{"graph_raw": "虍", "abbreviation": "tigr"}],
        }
        result = audit_generated_nonlatin_semantics.classify_case(
            {
                "semantic_component": "虎",
                "template_alt_graph": None,
            },
            graph_lookup,
        )
        self.assertEqual(result["classification"], "existing_inventory_variant")
        self.assertEqual(result["target_abbreviation"], "tigr")

    def test_classify_case_uses_template_alt_graph(self) -> None:
        result = audit_generated_nonlatin_semantics.classify_case(
            {
                "semantic_component": "帽",
                "template_alt_graph": "冃",
            },
            {},
        )
        self.assertEqual(result["classification"], "template_alt_graph")
        self.assertEqual(result["target_graph"], "冃")

    def test_classify_case_maps_hare_family_variant_to_existing_inventory(self) -> None:
        result = audit_generated_nonlatin_semantics.classify_case(
            {
                "semantic_component": "𭯍",
                "template_alt_graph": None,
            },
            {"兔": [{"graph_raw": "兔", "abbreviation": "lepus"}]},
        )
        self.assertEqual(result["classification"], "existing_inventory_variant")
        self.assertEqual(result["target_graph"], "兔")
        self.assertEqual(result["target_abbreviation"], "lepus")

    def test_current_unresolved_generated_semantics_are_empty(self) -> None:
        inventory = json.loads(
            (ROOT / "data/derived/nonlatin_generated_semantics.json").read_text(encoding="utf-8")
        )
        components = {row["semantic_component"] for row in inventory["components"]}
        self.assertEqual(components, set())
        self.assertEqual(inventory["summary"]["case_count"], 0)
        self.assertEqual(inventory["summary"]["unique_component_count"], 0)


if __name__ == "__main__":
    unittest.main()
