import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from render_editorial_book import reading_gloss_surfaces
from review_editorial_glosses import apply_decisions, gloss_queue, source_labels
from audit_editorial_surfaces import gloss_flags, prose_flags, source_label_reason
from editorial_model import earliest_verified, earliest_verified_work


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

    def test_source_only_review_preserves_gloss_and_distinct_same_work_witnesses(self):
        sources = self.edit["sources"] + [dict(self.edit["sources"][0], locator="3179.6")]
        apply_decisions(self.model, {"glosses": {}, "holds": {}, "commentary": {}, "expressions": {},
                                    "source_reviews": {"r": {**self.edit, "sources": sources}}}, self.registry)
        self.assertEqual(len(self.model["attestations"]), 2)
        self.assertEqual(self.model["pass3"]["glosses"], {})
        self.assertEqual(gloss_queue(self.model)["items"][0]["triage"], "missing")
        self.assertEqual(source_labels(self.model, self.registry), {"GY": 1})

    def test_work_census_distinguishes_witness_overlap_from_work_overlap(self):
        a = {"id": "a", "work": "guangyun", "verification": "verified",
             "graph_relation": "exact", "date_range": [1008, 1008]}
        same = dict(a, id="b")
        other = dict(a, id="c", work="jiyun", date_range=[1008, 1067])
        self.assertEqual(earliest_verified([a, same])["status"], "verified_but_not_ordered")
        self.assertEqual(earliest_verified_work([a, same]), "guangyun")
        self.assertIsNone(earliest_verified_work([a, same, other]))
        self.assertIsNone(earliest_verified_work([a, dict(other, date_range=None)]))
        self.assertEqual(earliest_verified_work([a, dict(other, date_range=[1037, 1067])]), "guangyun")

    def test_expanded_screen_checks_multiple_clauses_without_flagging_glossed_compounds(self):
        for text, reason in (("an insect, in 蠷螋", "generic_compound"),
                             ("bird called 鵁鶄", "generic_compound"),
                             ("a plant known as 枳椇", "generic_compound"),
                             ("in the reversed form 䃊𥒰", "bare_citation"),
                             ("low; in the word 青瑣", "bare_citation"),
                             ("a plant, glossed 菩", "unexplained_definition"),
                             ("in the name 突厥", "bare_citation"),
                             ("cross-reference to the level reading", "referral"),
                             ("meaning unknown", "meaning_not_supplied")):
            with self.subTest(text=text):
                self.assertIn(reason, {flag["reason"] for flag in gloss_flags(text)})
        for text in ("mole cricket, in 螻蛄", "in 𪅖𪆷, a white egret",
                     "a long-legged, crested bird called 鵁鶄",
                     "in 𥒰䃊, the name of a place outside a threshing ground",
                     "in 契丹, the name of the Khitan people"):
            with self.subTest(text=text):
                self.assertEqual(gloss_flags(text), [])

    def test_prose_screen_distinguishes_phonological_and_literal_cut(self):
        self.assertEqual(prose_flags("They cut wood. This is an exact graphic match."), [])
        text = r"Exact \dictfanqie{kuX}{公戶} gives doubt; the frozen packet cites two cuts."
        self.assertEqual({flag["reason"] for flag in prose_flags(text)},
                         {"qualification", "pronunciation_as_definition",
                          "production_language", "fanqie_wording"})

    def test_source_queue_distinguishes_checked_nonhead_from_unchecked_lead(self):
        reviewed = [{"relation": "variant", "work": "guangyun"}]
        self.assertEqual(source_label_reason([], reviewed, None, None, None),
                         "variant_or_comparison")
        lead = {"verification": "unverified", "graph_relation": "exact"}
        self.assertEqual(source_label_reason([lead], reviewed, None, None, None), "source_lead")
        self.assertEqual(source_label_reason([lead], reviewed, None, None, {"type": "reading"}),
                         "reading_uncertain")
        self.assertEqual(source_label_reason([lead], reviewed, None, None, {"type": "definition"}),
                         "source_lead")

    def test_prose_screen_checks_unexplained_graphic_formula_in_footnotes(self):
        self.assertEqual([f["expression"] for f in prose_flags("SWJZ: 从鬲。⺸聲。")],
                         ["从鬲。⺸聲。"])
        self.assertEqual(prose_flags("``从皿从缶，古聲'' ``with 皿 and 缶, and 古 as phonetic''."), [])
