import unittest
from pathlib import Path
import sys

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from audit_graphic_transliterations import apply_port
from editorial_graphics import graphic_transliteration


class GraphicPresentationTests(unittest.TestCase):
    def test_scoped_port_leaves_phonetic_value_and_outer_semantic_layer_intact(self):
        inherited = r"\textsuperscript{hom·}{\textsuperscript{port˸}}k\textoverset{b}{a}ṅ₂"
        root = {"text": inherited, "graphic_presentation": {
            "decision": "GT-001", "inherited": "port˸", "separator": "·",
        }}
        self.assertEqual(graphic_transliteration(root), inherited.replace("port˸", "port·"))
        self.assertEqual(root["text"], inherited)

    def test_inherited_or_unreviewed_presentation_is_unchanged(self):
        for text in (r"\textsuperscript{sol˸}kuyr", r"\textsuperscript{port˸}raṅ",
                     r"myn\textsuperscript{˸aur}"):
            self.assertEqual(graphic_transliteration({"text": text}), text)

    def test_stale_suffix_or_duplicate_annotation_is_rejected(self):
        decision = {"decision": "GT-001", "inherited": "port:", "separator": "·"}
        for text in (r"\textsuperscript{port˸}quay", r"quay\textsuperscript{port:}",
                     r"\textsuperscript{port:}\textsuperscript{port·}quay"):
            with self.assertRaisesRegex(ValueError, "Stale or unsupported"):
                graphic_transliteration({"text": text, "graphic_presentation": decision})

    def test_application_requires_exactly_the_reviewed_roots(self):
        inherited = r"\textsuperscript{port˸}kak"
        model = {"layout": [{"root": "r", "occurrence": "o"}], "occurrences": {
            "o": {"series": "02-01", "graph_tokens": ["閣"], "transliterations": {"r": {"text": inherited}}},
        }}
        decisions = {"decision": "GT-001", "prefixes": {"port˸": {"02-01": "閣"}}}
        revised = apply_port(model, decisions)
        root = revised["occurrences"]["o"]["transliterations"]["r"]
        self.assertEqual(graphic_transliteration(root), r"\textsuperscript{port·}kak")
        self.assertEqual(model["occurrences"]["o"]["transliterations"]["r"], {"text": inherited})
        with self.assertRaisesRegex(ValueError, "Unreviewed or stale"):
            apply_port(model, {"decision": "GT-001", "prefixes": {"port˸": {"02-01": "閤"}}})
