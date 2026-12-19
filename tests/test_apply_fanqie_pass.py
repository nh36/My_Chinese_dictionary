from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from apply_fanqie_pass import CutNetwork
from editorial_fanqie import spellers
from editorial_mc_display import display_mc
from editorial_model import valid_fanqie_derivation
from render_editorial_book import reviewed_prose
from standardize_editorial_mc import inherited_h_category, standardize_readings


class FanqiePassTests(unittest.TestCase):
    def setUp(self):
        self.model = {"readings": {}, "attestations": {}}
        self.add("exact", "guangyun", "子力切", "tsik")
        self.add("upper", "guangyun", "子悉切", "tsit")
        self.add("lower", "guangyun", "渠力切", "gik")
        self.add("later", "jiyun", "子力切", "dzik")

    def add(self, aid, work, cut, form):
        self.model["readings"][aid] = {"transcription": form}
        self.model["attestations"][aid] = {"reading": aid, "work": work, "transmitted_fanqie": cut,
                                           "verification": "specified_unverified", "locator": "test"}

    def test_exact_requires_role_corroboration_from_other_pairs_in_the_same_work(self):
        network = CutNetwork(self.model)
        accepted = network.analyze("guangyun", "子力")
        self.assertEqual(accepted["selection"]["reading"], "tsik")
        self.assertEqual(accepted["selection"]["upper_basis"], ["upper"])
        self.assertEqual(accepted["selection"]["lower_basis"], ["lower"])
        self.assertEqual(accepted["held_out"], [])
        self.assertIsNone(network.analyze("jiyun", "子力")["selection"])
        self.add("conflict", "guangyun", "子力反", "dzik")
        self.assertIsNone(CutNetwork(self.model).analyze("guangyun", "子力")["selection"])

    def test_derivation_is_separate_from_witness_evidence_and_preserves_cut(self):
        result = CutNetwork(self.model).analyze("guangyun", "子力")["selection"]
        cut = "子〈字〉力切"
        clause = {"start": 0, "end": len(cut), "original": cut,
                  "kind": "reviewed_unpaired_fanqie", "fanqie": cut}
        note = {"text": cut, "clauses": [clause]}
        self.assertEqual(spellers(cut), "子力")
        self.assertEqual(reviewed_prose(note), rf"\dictcut{{{cut}}}")
        clause["pass2"] = {
            "transcription": "tsik",
            "phonology": {"work": "guangyun", "spellers": "子力", **result},
            "attestation": {"work": "guangyun", "status": "inherited_claim_not_reverified", "reason": "test"},
        }
        registry = {"works": {"guangyun": {}, "jiyun": {}}}

        def valid():
            return valid_fanqie_derivation(clause, self.model["readings"], self.model["attestations"], registry)

        self.assertFalse(valid())
        clause["pass2"]["phonology"]["annotation_evidence"] = "Test: the annotation is not a second speller."
        self.assertTrue(valid())
        self.assertEqual(reviewed_prose(note), rf"\dictfanqie{{tsik}}{{{cut}}}")
        clause["pass2"]["attestation"]["work"] = "jiyun"
        self.assertFalse(valid())

    def test_inherited_h_requires_the_cut_category_not_the_graph_alone(self):
        readings = {"open": {"occurrence": "g", "transcription": "ha"},
                    "voiced": {"occurrence": "g", "transcription": "ha"},
                    "voiceless": {"occurrence": "g", "transcription": "ha"}}
        model = {"readings": readings, "occurrences": {"g": {"series": "00-01", "graph_tokens": ["呵"]}},
                 "attestations": {
                     "a": {"reading": "voiced", "work": "guangyun", "transmitted_fanqie": "胡歌切"},
                     "b": {"reading": "voiceless", "work": "guangyun", "transmitted_fanqie": "呼歌切"},
                 }}
        from collections import defaultdict
        cuts = defaultdict(list, {("guangyun", "胡歌"): [{"category": "匣"}],
                                  ("guangyun", "呼歌"): [{"category": "曉"}]})
        shengfu = cuts, defaultdict(list)
        held = standardize_readings(model, {}, shengfu, {})
        self.assertEqual(set(held), {"open"})
        self.assertEqual(display_mc(readings["voiced"]), "ḫa")
        self.assertEqual(display_mc(readings["voiceless"]), "ha")
        self.assertEqual(readings["voiced"]["transcription"], "ha")
        self.assertFalse(inherited_h_category([("a", {**model["attestations"]["a"], "work": "jiyun"})], shengfu))

    def test_authorial_cut_keeps_written_spellers_and_rejects_stale_anchor(self):
        cut = "方〈芳〉廢切"
        clause = {"start": 0, "end": len(cut), "original": cut, "fanqie": cut,
                  "kind": "reviewed_unpaired_fanqie",
                  "editorial_cut": {"transmitted": cut, "form": "phiəyH", "analysis_cut": "芳廢切",
                                    "spelling_source": "Guangyun", "phonological_basis": "Jiyun"}}
        note = {"text": cut, "clauses": [clause]}
        self.assertEqual(reviewed_prose(note), rf"\dictfanqie{{phiəyH}}{{{cut}}}")
        clause["editorial_cut"]["transmitted"] = "芳廢切"
        with self.assertRaisesRegex(ValueError, "stale"):
            reviewed_prose(note)
