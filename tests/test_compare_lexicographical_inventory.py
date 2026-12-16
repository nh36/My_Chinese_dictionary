import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from compare_lexicographical_inventory import compare


class CompareLexicographicalInventoryTests(unittest.TestCase):
    def test_exact_transcription_does_not_confirm_a_different_witness(self):
        registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_text())
        model = {
            "occurrences": {"o": {"graph_tokens": ["古"]}, "v": {"graph_tokens": ["𠙲", "古"]}},
            "readings": {"r": {"occurrence": "o", "transcription": "kuX"}},
            "attestations": {"a": {"reading": "r", "work": "guangyun", "verification": "verified",
                                   "graph_relation": "exact", "edition": "guangyun-zecuntang",
                                   "transmitted_fanqie": "公戶切"}},
        }
        source = {"id": "sample", "graph": "古", "transcription": "kuX", "work": "guangyun",
                  "locator": "上聲 姥", "fanqie": "公戶切", "edition": "guangyun-zecuntang"}
        cases = [
            ({}, "exact_graph_reading_and_verified_cut"),
            ({"edition": "guangyun-sibu-congkan"}, "exact_graph_reading_witness_unverified"),
            ({"fanqie": "工戶切"}, "exact_graph_reading_cut_differs"),
            ({"transcription": "kuH"}, "additional_reading_candidate"),
            ({"graph": "𠙲"}, "graphic_expression_review"),
            ({"graph": "故"}, "additional_graph_candidate"),
            ({"role": "cited_variant"}, "cited_variant_reading_match"),
            ({"role": "cited_variant", "graph": "故"}, "cited_variant_review"),
        ]
        result = compare(model, [{**source, **changes, "id": str(i)}
                                 for i, (changes, _) in enumerate(cases)], registry)
        self.assertEqual([row["disposition"] for row in result["rows"]], [status for _, status in cases])
        self.assertEqual(result["rows"][1]["other_work_cuts"], ["公戶切"])
        self.assertEqual(result["rows"][4]["graphic_expression_occurrences"], ["v"])
