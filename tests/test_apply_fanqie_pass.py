from pathlib import Path
import sys
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from apply_fanqie_pass import CutNetwork
from editorial_fanqie import spellers
from editorial_model import valid_fanqie_derivation
from render_editorial_book import reviewed_prose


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
