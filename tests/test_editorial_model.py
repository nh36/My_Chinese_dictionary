import copy
import json
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from editorial_model import earliest_verified, mint_id, title_aliases, validate_inventory
from editorial_store import load_inventory, write_store
from audit_editorial_inventory import missing_gloss_queue


class EditorialModelTests(unittest.TestCase):
    def setUp(self):
        self.registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_text())
        self.model = {
            "format_version": 1,
            "series": {"01-01": {"kind": "table", "cross_references": []}},
            "occurrences": {
                "head": {"series": "01-01", "parent": None, "graphic_expression": "古", "graph_tokens": ["古"]},
                "child": {"series": "01-01", "parent": "head", "graphic_expression": "㼋", "graph_tokens": ["㼋"]},
            },
            "readings": {
                "reading": {"occurrence": "child", "transcription": "ñiəX", "gloss_status": "present",
                            "status": "inherited", "verification": "unreviewed",
                            "earliest_attestation": earliest_verified([])},
            },
            "senses": {"sense": {"reading": "reading", "english": "dried greens"}},
            "attestations": {},
            "notes": {},
        }

    def test_graph_identity_and_parent_cycles_are_validated(self):
        validate_inventory(self.model, self.registry)
        bad = copy.deepcopy(self.model)
        bad["occurrences"]["head"]["parent"] = "child"
        with self.assertRaisesRegex(ValueError, "parent chain"):
            validate_inventory(bad, self.registry)
        self.model["senses"]["sense"]["reading"] = "invalid"
        with self.assertRaisesRegex(ValueError, "lexical sense"):
            validate_inventory(self.model, self.registry)

    def test_resource_is_not_a_witness_and_variant_does_not_set_earliest(self):
        attestation = {
            "reading": "reading", "work": "qieyun", "witness": "suzuki-rhyme-book-database",
            "graph_relation": "variant", "graph": "茹", "verification": "verified",
            "locator": "汝小韻", "date_range": [600, 800],
        }
        self.model["attestations"]["example"] = attestation
        with self.assertRaisesRegex(ValueError, "witness"):
            validate_inventory(self.model, self.registry)
        attestation["resource"] = attestation["witness"]
        attestation["witness"] = "qieyun-p5531"
        validate_inventory(self.model, self.registry)
        attestation["graph_relation"] = "exact"
        with self.assertRaisesRegex(ValueError, "exact graph"):
            validate_inventory(self.model, self.registry)

    def test_uncertain_chronology_does_not_pick_an_earliest_source_label(self):
        def exact(ident, dates):
            return {"id": ident, "date_range": dates, "verification": "verified", "graph_relation": "exact"}

        first = exact("first", [600, 800])
        self.assertEqual(earliest_verified([first, exact("overlap", [750, 850])])["attestation"], None)
        self.assertEqual(earliest_verified([exact("later", [1008, 1008]), first])["attestation"], "first")
        self.assertEqual(earliest_verified([first, exact("undated", None)])["attestation"], None)

    def test_minted_identity_includes_immutable_occurrence_locator(self):
        self.assertNotEqual(mint_id("graph", "baseline", "01-01", "block-a"),
                            mint_id("graph", "baseline", "01-01", "block-b"))
        self.assertEqual(title_aliases(self.registry)["guangyun"], "guangyun")

    def test_layout_cannot_omit_readings_or_use_dangling_presentation_nodes(self):
        layout = [{"graph": "head"}, {"graph": "child"}, {"reading": "reading", "sense": "sense"}]
        self.model["layout"] = layout
        validate_inventory(self.model, self.registry)
        layout.append({"root": "unknown", "occurrence": "head"})
        with self.assertRaisesRegex(ValueError, "layout transliteration"):
            validate_inventory(self.model, self.registry)
        layout[:] = [{"literal": "Nowhere"}]
        with self.assertRaisesRegex(ValueError, "does not display all reading"):
            validate_inventory(self.model, self.registry)

    def test_layout_cannot_lose_or_duplicate_a_gloss_or_print_an_implicit_graph(self):
        self.model["occurrences"]["child"]["display_status"] = "implicit"
        layout = [{"graph": "head"}, {"reading": "reading"}]
        self.model["layout"] = layout
        with self.assertRaisesRegex(ValueError, "does not display all sense_display"):
            validate_inventory(self.model, self.registry)
        layout.append({"sense_display": "sense"})
        validate_inventory(self.model, self.registry)
        layout[-2]["sense"] = "sense"
        with self.assertRaisesRegex(ValueError, "Duplicate layout sense_display"):
            validate_inventory(self.model, self.registry)
        layout.pop()
        layout.append({"graph": "child"})
        with self.assertRaisesRegex(ValueError, "Unexpected layout graph"):
            validate_inventory(self.model, self.registry)

    def test_layout_rejects_a_public_wrapper_for_an_internal_note(self):
        body = {"scope": "series", "target": "01-01", "kind": "published_series_note",
                "disposition": "internal", "text": "Private text"}
        self.model["notes"] = {
            "body": body, "wrapper": {"scope": "series", "target": "01-01", "kind": "printed_series_footnote",
                                      "disposition": "public", "number": 1, "body_note": "body"},
        }
        self.model["layout"] = [{"graph": "head"}, {"graph": "child"}, {"reading": "reading", "sense": "sense"},
                                {"footnote": "wrapper"}]
        with self.assertRaisesRegex(ValueError, "Internal note used in layout"):
            validate_inventory(self.model, self.registry)

    def test_layout_cannot_omit_commentary_or_duplicate_a_linked_footnote_body(self):
        prose = {"scope": "series", "target": "01-01", "disposition": "needs_classification"}
        self.model["notes"] = {
            "commentary": {**prose, "kind": "published_series_commentary", "text": "Justified comparison."},
            "body": {**prose, "kind": "published_series_note", "text": "A qualification."},
            "wrapper": {**prose, "kind": "printed_series_footnote", "disposition": "public",
                        "number": 1, "body_note": "body"},
        }
        layout = [{"graph": "head"}, {"graph": "child"}, {"reading": "reading", "sense": "sense"},
                  {"footnote": "wrapper"}]
        self.model["layout"] = layout
        with self.assertRaisesRegex(ValueError, "does not display all note"):
            validate_inventory(self.model, self.registry)
        layout.append({"series_note": "commentary"})
        validate_inventory(self.model, self.registry)
        layout.append({"series_note": "body"})
        with self.assertRaisesRegex(ValueError, "Duplicate layout note: body"):
            validate_inventory(self.model, self.registry)

    def test_missing_gloss_candidates_distinguish_repetition_from_polyphony(self):
        head, child = self.model["occurrences"].values()
        self.model["occurrences"].update(repeat={**child, "parent": "head"},
                                         elsewhere={**child, "series": "01-02", "parent": None})
        original = self.model["readings"]["reading"]
        for ident, owner, form in (("local", "repeat", "ñiəX"), ("other", "elsewhere", "ñiəX"),
                                  ("polyphonic", "child", "kuX"), ("unrelated", "head", "ñiəX")):
            self.model["readings"][ident] = {**original, "occurrence": owner, "transcription": form,
                                             "gloss_status": "missing"}
        queue = {item["reading"]: item for item in missing_gloss_queue(self.model)["items"]}
        self.assertEqual(queue["local"]["reason"], "same_graph_and_reading_in_series")
        self.assertEqual(queue["other"]["reason"], "same_graph_and_reading_in_other_series")
        self.assertEqual(queue["other"]["exact_candidates"], ["reading"])
        self.assertEqual(queue["polyphonic"]["exact_candidates"], [])
        self.assertEqual(queue["polyphonic"]["other_readings_on_occurrence"], ["reading"])
        self.assertEqual(queue["unrelated"]["reason"], "no_gloss_comparison")

    def test_persisted_inventory_preserves_layout_and_rejects_duplicate_ids(self):
        self.model["layout"] = [{"graph": "head"}, {"literal": "\\item \u2028"}, {"graph": "child"},
                                {"reading": "reading", "sense": "sense"}]
        self.model["exceptions"] = []
        self.model["legacy_surface_diagnostics"] = [{"series": "01-01", "line": 10, "raw": "㼋"}]
        with tempfile.TemporaryDirectory() as temp_dir:
            path = Path(temp_dir) / "store"
            write_store(self.model, path, self.registry)
            self.assertEqual(load_inventory(path), self.model)
            self.assertTrue((path / "legacy_surface_diagnostics.jsonl").is_file())
            with self.assertRaises(FileExistsError):
                write_store(self.model, path, self.registry)
            readings = path / "readings.jsonl"
            row = readings.read_text(encoding="utf-8")
            readings.write_text(row * 2, encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "duplicate ID"):
                load_inventory(path)
