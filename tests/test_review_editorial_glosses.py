import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from render_editorial_book import reading_gloss_surfaces
from review_editorial_glosses import apply_decisions, gloss_queue, source_labels


class ReviewEditorialGlossesTest(unittest.TestCase):
    def setUp(self):
        self.registry = {"works": {"guangyun": {"label": "GY", "date_range": [1008, 1008]}}}
        self.model = {
            "occurrences": {"graph": {"series": "35-20", "graph_tokens": ["𥁔"]},
                            "hidden": {"series": "07-14", "graph_tokens": ["緹"]}},
            "readings": {
                "r": {"occurrence": "graph", "transcription": "xiemH", "gloss_status": "missing",
                      "mc_display": {"original": "xiemH", "form": "hiemH", "basis": "exact record"},
                      "earliest_attestation": {"status": "not_established", "attestation": None}},
                "s": {"occurrence": "hidden", "transcription": "thegX", "gloss_status": "missing"},
            },
            "layout": [{"reading": "r", "italic_prefix": r"\textit{"},
                       {"reading": "s", "italic_prefix": r"\textit{",
                        "mc_suppress": {"reading": "s", "original": "thegX", "basis": "malformed"}}],
            "attestations": {}, "senses": {}, "notes": {}, "exceptions": [],
        }
        self.edit = {"series": "35-20", "graph": "𥁔", "original": "xiemH", "display": "hiemH",
                     "original_sense": None, "previous_english": None, "english": "a cup",
                     "sources": [{"work": "guangyun", "locator": "3179.5", "cut": "孚梵切",
                                  "relation": "headed_cross_reference", "basis": "上同"}],
                     "public_note": {"marker": "G1", "text": "Same as above."}}

    def decisions(self):
        return {"glosses": {"r": self.edit}, "holds": {}, "expressions": {}, "commentary": {}}

    def test_queue_uses_visible_reviewed_notation_and_preserves_inherited_form(self):
        item, = gloss_queue(self.model)["items"]
        self.assertEqual((item["reading"], item["original"], item["display"]), ("r", "xiemH", "hiemH"))
        apply_decisions(self.model, self.decisions(), self.registry)
        self.assertEqual(gloss_queue(self.model)["items"], [])
        self.assertEqual(source_labels(self.model, self.registry), {"GY": 1})
        self.assertEqual(self.model["readings"]["r"]["transcription"], "xiemH")
        gloss, note = reading_gloss_surfaces(self.model, self.model["layout"][0],
                                            lambda t: [{"literal": t}], self.registry)
        self.assertEqual((gloss, note), (("gloss", "a cup"), ("charfootnote", "G1", "Same as above.")))

    def test_variant_can_gloss_but_does_not_earn_an_exact_source_label(self):
        self.edit["sources"][0]["relation"] = "variant"
        apply_decisions(self.model, self.decisions(), self.registry)
        self.assertEqual(gloss_queue(self.model)["items"], [])
        self.assertEqual(source_labels(self.model, self.registry), {})

    def test_citation_only_gloss_remains_queued_until_explained(self):
        self.model["layout"][0]["sense"] = "compound"
        self.model["readings"]["r"]["gloss_status"] = "present"
        self.model["senses"]["compound"] = {"english": "in the expression 𥁔盤"}
        self.edit.update(original_sense="compound", previous_english="in the expression 𥁔盤")
        item, = gloss_queue(self.model)["items"]
        self.assertEqual((item["triage"], item["expression"]), ("incomplete", "𥁔盤"))
        self.edit["english"] = "a cup, in 𥁔盤"
        apply_decisions(self.model, self.decisions(), self.registry)
        self.assertEqual(gloss_queue(self.model)["items"], [])

    def test_citation_only_overlay_does_not_close_gloss_queue_item(self):
        self.edit["english"] = "in 𥁔盤"
        apply_decisions(self.model, self.decisions(), self.registry)
        item, = gloss_queue(self.model)["items"]
        self.assertEqual((item["triage"], item["expression"]), ("incomplete", "𥁔盤"))

    def test_unglossed_head_placeholders_remain_incomplete(self):
        self.model["layout"][0]["sense"] = "placeholder"
        self.model["readings"]["r"]["gloss_status"] = "present"
        for text in ("no gloss in the Shuōwén; used as a component",
                     "a head with no separate gloss; the entry cites another cut",
                     "an alternate pronunciation of 裛; no separate gloss is given",
                     "a separately headed departing reading without a gloss"):
            with self.subTest(text=text):
                self.model["senses"]["placeholder"] = {"english": text}
                item, = gloss_queue(self.model)["items"]
                self.assertEqual((item["reading"], item["triage"]), ("r", "incomplete"))
        self.model["senses"]["placeholder"]["english"] = "a cup; no gloss in the Shuōwén"
        self.assertEqual(gloss_queue(self.model)["items"], [])

    def test_unglossed_overlay_remains_incomplete(self):
        self.edit["english"] = "a separately headed departing reading without a gloss"
        apply_decisions(self.model, self.decisions(), self.registry)
        item, = gloss_queue(self.model)["items"]
        self.assertEqual((item["reading"], item["triage"]), ("r", "incomplete"))

    def test_stale_reviewed_reading_rejects_decision(self):
        self.edit["display"] = "xiəmH"
        with self.assertRaisesRegex(ValueError, "Stale Pass 3 reading/gloss anchor"):
            apply_decisions(self.model, self.decisions(), self.registry)

    def test_edition_date_controls_order_of_exact_witnesses(self):
        self.registry["works"]["yupian"] = {"date_range": [543, 543]}
        self.registry["editions"] = {"expanded": {"work": "yupian", "date_range": [1013, 1013]}}
        self.edit["sources"].append({"work": "yupian", "edition": "expanded", "locator": "vol. 1",
                                     "cut": "孚梵切", "relation": "headed", "basis": "杯也"})
        apply_decisions(self.model, self.decisions(), self.registry)
        witness, = (a for a in self.model["attestations"].values() if a["work"] == "yupian")
        self.assertEqual(witness["date_range"], [1013, 1013])
        self.assertEqual(source_labels(self.model, self.registry), {"GY": 1})

    def test_secondary_reading_evidence_does_not_claim_a_historical_attestation(self):
        self.registry["resources"] = {"bs": {"kind": "secondary_compilation"}}
        self.edit["sources"] = [{"resource": "bs", "locator": "p. 2, row 4", "reading": "hiemH",
                                 "relation": "secondary_reading", "basis": "Reading-specific English gloss."}]
        apply_decisions(self.model, self.decisions(), self.registry)
        self.assertEqual(gloss_queue(self.model)["items"], [])
        self.assertEqual(self.model["attestations"], {})
        self.assertEqual(source_labels(self.model, self.registry), {})

    def test_secondary_evidence_for_different_reading_is_rejected(self):
        self.registry["resources"] = {"bs": {"kind": "secondary_compilation"}}
        self.edit["sources"] = [{"resource": "bs", "locator": "p. 2, row 4", "reading": "hiem",
                                 "relation": "secondary_reading", "basis": "Distinct level reading."}]
        with self.assertRaisesRegex(ValueError, "Invalid Pass 3 source"):
            apply_decisions(self.model, self.decisions(), self.registry)
