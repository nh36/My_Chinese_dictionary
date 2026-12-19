import json
import shutil
import subprocess
import unittest
from pathlib import Path
import sys
from tempfile import TemporaryDirectory

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from audit_graphic_transliterations import apply_port
from apply_graphic_transliteration_batch import (
    add_root, anchored_addition, apply_batch, classify_anchored_matches, classify_convergences, new_collisions, recover_root_owner,
    read_decisions, verify_printed_labels,
)
from editorial_graphics import check_added_root, graphic_transliteration, root_anchor
from migrate_editorial_inventory import replay
from render_editorial_book import MACROS, graphic_inventory_rows, heading_links, render_semantic, verify_semantic_surfaces


class GraphicPresentationTests(unittest.TestCase):
    def test_repeated_heading_links_to_the_earlier_occurrence_not_the_series(self):
        first = {"series": "01-57", "role": "member", "graph_tokens": ["苴"],
                 "graphic_expression": "苴"}
        second = dict(first, role="subordinate_phonetic", graphic_expression=r"{\Large{苴}}")
        edit = {"target": "first", "original": second["graphic_expression"], "basis": "Earlier lexical display."}
        model = {"layout": [{"literal": r"\begin{document}"}, {"graph": "first"},
                            {"literal": r"\begin{itemize}\item "}, {"graph": "repeat"},
                            {"literal": r"\end{itemize}\end{document}"}],
                 "occurrences": {"first": first, "repeat": second},
                 "pass3": {"heading_links": {"repeat": edit}}}
        tex = render_semantic(model, {"works": {}})
        self.assertIn(r"\hypertarget{first}{}\dictgraph{苴}", tex)
        self.assertIn(r"\dictgroup{\dictsubhead{\dictgraph{{\Large{苴}}}}}{first}", tex)
        edit["target"] = "repeat"
        with self.assertRaisesRegex(ValueError, "Invalid repeated heading link"):
            heading_links(model)

    @unittest.skipUnless(shutil.which("xelatex") and shutil.which("pdftotext"), "requires XeLaTeX and Poppler")
    def test_repeat_heading_and_derivative_use_separate_pdf_lines(self):
        tex = (r"\documentclass{article}\usepackage{hyperref}" + MACROS
               + r"\begin{document}\hypertarget{earlier}{}Earlier."
                 r"\begin{itemize}\item \dictgroup{Parent}{earlier}Derivative."
                 r"\end{itemize}\end{document}")
        with TemporaryDirectory() as directory:
            path = Path(directory)
            (path / "book.tex").write_text(tex, encoding="utf-8")
            subprocess.run(["xelatex", "-no-shell-escape", "-halt-on-error", "-interaction=batchmode", "book.tex"],
                           cwd=path, check=True, capture_output=True)
            lines = subprocess.check_output(["pdftotext", "-layout", str(path / "book.pdf"), "-"],
                                            text=True).splitlines()
        self.assertTrue(any("Parent" in line and "see earlier entry" in line for line in lines))
        self.assertTrue(any("Derivative" in line and "Parent" not in line for line in lines))

    def test_retired_inventory_note_is_removed_only_from_the_exact_review_row(self):
        inherited = r"\item 鼓 \textbf{tabur} --- (only in 鼛?)"
        model = {"series": {}, "occurrences": {}, "readings": {},
                 "layout": [{"literal": "\\begin{document}\n" + inherited + "\n"}]}
        registry = {"works": {}, "items": [{"graph_raw": "鼓", "abbreviation": "tabur",
                                             "expanded_latin": "tabur", "scope": "general", "notes": None,
                                             "sources": [{"label_notes": "(only in 鼛?)"}]}]}
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "graphic_inventory_note_removals": {"tabur": "(only in 鼛?)"}}
        revised, _ = apply_batch(model, registry, policy, {})
        self.assertIn(inherited + "\n", replay(revised))
        proof = render_semantic(revised, registry)
        self.assertIn(r"\item 鼓 \textbf{tabur}" + "\n", proof)
        self.assertNotIn(inherited, proof)
        revised["layout"][0]["literal"] += inherited + "\n"
        with self.assertRaisesRegex(ValueError, "no unique inherited row"):
            render_semantic(revised, registry)

    def test_scoped_edits_keep_multiple_layers_overset_and_subscript(self):
        inherited = r"\textsuperscript{hom·}{\textsuperscript{vest˸}}k\textoverset{b}{a}ṅ₂"
        decision = {"decision": "GT-008", "anchor": root_anchor(inherited),
                    "edits": [["vest˸", "vestˣ"], ["", "·av"]]}
        self.assertEqual(graphic_transliteration({"text": inherited, "graphic_presentation": decision}),
                         inherited.replace("vest˸", "vestˣ") + r"\textsuperscript{·av}")
        with self.assertRaisesRegex(ValueError, "Stale"):
            graphic_transliteration({"text": inherited + "₃", "graphic_presentation": decision})

    def test_added_roots_are_stable_and_reject_arbitrary_tex(self):
        model = {"occurrences": {"o": {"series": "23-05", "graph_tokens": ["瞯"]}}}
        node = add_root(model, "o", "r", r"\textsuperscript{ocul·}ken", "Shared graphic value.")
        root = model["occurrences"]["o"]["transliterations"][node["root"]]
        check_added_root(root)
        self.assertEqual(root["graphic_addition"]["reading"], "r")
        with self.assertRaisesRegex(ValueError, "Invalid added"):
            check_added_root({**root, "text": r"\input{unchecked}"})
        with self.assertRaisesRegex(ValueError, "already has a root"):
            add_root(model, "o", "r", "ken", "Shared graphic value.")

    def test_enclosed_determiner_keeps_the_marker_on_the_inside(self):
        inherited = r"myn\textsuperscript{˸cor}"
        value = r"myn\textsuperscript{ˣcor}"
        self.assertEqual(graphic_transliteration({
            "text": inherited, "graphic_presentation": {
                "decision": "GT-008", "anchor": root_anchor(inherited), "edits": [["˸cor", "ˣcor"]],
            },
        }), value)
        check_added_root({"text": value, "graphic_addition": {
            "decision": "GT-004", "evidence": "Heart enclosed by 門.", "reading": "r",
        }})

    def test_reading_specific_graphic_anchor_rejects_another_occurrence_of_same_graph(self):
        model = {
            "occurrences": {oid: {"series": "18-09", "graph_tokens": ["拖"]} for oid in ("a", "b")},
            "readings": {"r1": {"occurrence": "a", "transcription": "daX"},
                         "r2": {"occurrence": "b", "transcription": "tha"}},
        }
        decision = ["18-09 拖", "daX", "man·lay", "Shared graphic treatment."]
        self.assertEqual(anchored_addition(model, "r1", decision), ("man·lay", "Shared graphic treatment.", ""))
        with self.assertRaisesRegex(ValueError, "Stale graphic addition anchor"):
            anchored_addition(model, "r2", decision)

    def test_graphic_recovery_replays_the_unmodified_literal(self):
        inherited = "\t%diao1\n" + r"{tiw\large{\textsuperscript{·crin}}}," + "\n"
        model = {"occurrences": {"o": {"series": "13-26", "graph_tokens": ["彫"]}},
                 "readings": {"r": {"occurrence": "o", "transcription": "tew"}},
                 "layout": [{"kind": "legacy_presentation", "literal": inherited}]}
        decision = ["13-26 彫", "tew", r"tiw\textsuperscript{·crin}", "Inherited suffix.", root_anchor(inherited)]
        value, reason, legacy = anchored_addition(model, "r", decision, model["layout"])
        node = add_root(model, "o", "r", value, reason, legacy)
        model["layout"].append(node)
        self.assertEqual(replay(model), inherited)
        self.assertEqual(graphic_transliteration(model["occurrences"]["o"]["transliterations"][node["root"]]), value)
        with self.assertRaisesRegex(ValueError, "Stale graphic recovery literal"):
            anchored_addition(model, "r", decision, model["layout"])

    def test_graphic_ownership_recovery_preserves_replay_and_rejects_drift(self):
        body = r"{\textsuperscript{tibia·}}qoy"
        occurrences = {
            "old": {"series": "19-07", "graph_tokens": ["和"], "transliterations": {
                "root": {"text": body, "prefix": r"\large{"}, "other": {"text": "qoy"}}},
            "new": {"series": "19-07", "graph_tokens": ["龢"], "graphic_expression": "龢"},
        }
        layout = [{"root": "root", "occurrence": "old"}, {"literal": "},\n"},
                  {"graph": "new", "markup": "龢"}, {"literal": "\t%he2\n"}]
        model = {"occurrences": occurrences, "layout": layout}
        before = replay(model)
        decision = {"source": "19-07 和", "target": "19-07 龢", "root": "root", "anchor": root_anchor(body)}
        with self.assertRaisesRegex(ValueError, "Stale graphic ownership"):
            recover_root_owner(occurrences, "new", {**decision, "anchor": "stale"}, layout)
        recover_root_owner(occurrences, "new", decision, layout)
        self.assertEqual(list(occurrences["old"]["transliterations"]), ["other"])
        self.assertEqual(occurrences["new"]["transliterations"]["root"]["text"], body)
        self.assertEqual(replay(model), before)

    def test_graphic_recovery_keeps_trailing_comment_in_compatibility_order(self):
        inherited = "}}\n" + r"{\Large{qay}}," + "\n%ke3\n"
        model = {"occurrences": {"o": {"series": "18-01", "graph_tokens": ["可"]}},
                 "readings": {"r": {"occurrence": "o", "transcription": "khaX"}},
                 "layout": [{"kind": "legacy_presentation", "literal": inherited}]}
        decision = ["18-01 可", "khaX", "qay", "Recover printed value.", root_anchor(inherited)]
        value, reason, legacy = anchored_addition(model, "r", decision, model["layout"])
        node = add_root(model, "o", "r", value, reason, legacy)
        model["layout"].append(node)
        self.assertEqual(model["layout"][0]["literal"], "}}\n")
        check_added_root(model["occurrences"]["o"]["transliterations"][node["root"]])
        self.assertEqual(replay(model), inherited)
        invalid = inherited + "ordinary text\n"
        layout = [{"kind": "legacy_presentation", "literal": invalid}]
        with self.assertRaisesRegex(ValueError, "Invalid graphic recovery literal"):
            anchored_addition(model, "r", [*decision[:-1], root_anchor(invalid)], layout)

    def test_unclassified_convergence_is_rejected(self):
        rows = [
            {"occurrence": "a", "key": "18-05 鵝", "before": r"ṅay\textsuperscript{·av}",
             "after": r"ṅay\textsuperscript{·av}"},
            {"occurrence": "b", "key": "18-05 鵞", "before": r"ṅay\textsuperscript{:av}",
             "after": r"ṅay\textsuperscript{·av}"},
        ]
        groups = new_collisions(rows, "after")
        with self.assertRaisesRegex(ValueError, "Unreviewed convergence"):
            classify_convergences(groups, {})
        classify_convergences(groups, {"18-05 鵝|18-05 鵞": "intentional_variant"})
        self.assertEqual(groups[0]["disposition"], "intentional_variant")

    def test_used_label_requires_printed_inventory_entry(self):
        heading = r"\markright{Semantic Component Abbreviations}" + "\n"
        body = r"\end{itemize}\textbf{gress}"
        with self.assertRaisesRegex(ValueError, "gress"):
            verify_printed_labels({"gress"}, heading + body)
        verify_printed_labels({"gress"}, heading + r"\item 彳 \textbf{gress} gressus" + "\n" + body)

    def test_anchored_match_register_detects_a_new_occurrence_of_the_same_graph(self):
        surface = r"\textsuperscript{aq·}wa"
        groups = [{"surface": surface, "members": [
            {"key": "01-23 污"}, {"key": "01-23 汙"},
        ]}]
        decisions = {surface: ["intentional_variant", ["01-23 汙", "01-23 污"]]}
        classify_anchored_matches(groups, decisions)
        self.assertEqual(groups[0]["disposition"], "intentional_variant")
        groups[0]["members"].append({"key": "01-23 污"})
        with self.assertRaisesRegex(ValueError, "Unreviewed anchored match"):
            classify_anchored_matches(groups, decisions)
        with self.assertRaisesRegex(ValueError, "Stale anchored match"):
            classify_anchored_matches([], decisions)

    def test_reviewed_han_layer_preserves_the_phonetic_body_and_requires_exact_token(self):
        inherited = r"k\textoverset{b}{y}m\textsuperscript{˸云}"
        model = {"layout": [{"root": "r", "occurrence": "o"}], "occurrences": {
            "o": {"series": "38-03", "graph_tokens": ["侌"], "transliterations": {"r": {"text": inherited}}},
        }}
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {"38-03 侌": "Held."},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "han_review": {"replacements": {"38-03 侌": ["˸云", "·nimb", "Cloud layer."]}}}
        registry = {"items": [{"graph_raw": "雲", "abbreviation": "nimb", "expanded_latin": "nimbus"}]}
        revised, report = apply_batch(model, registry, policy, {})
        rendered = graphic_transliteration(revised["occurrences"]["o"]["transliterations"]["r"])
        self.assertEqual(rendered, inherited.replace("˸云", "·nimb"))
        self.assertEqual(report["counts"]["han"], {"implemented": 1})
        policy["han_review"]["replacements"]["38-03 侌"][0] = ":云"
        with self.assertRaisesRegex(ValueError, "Stale reviewed Han layer"):
            apply_batch(model, registry, policy, {})

    def test_exact_position_review_normalizes_only_the_nested_layer(self):
        inherited = r"\textsuperscript{oss·}\textsuperscript{tect˸}ɡon"
        root = {"text": inherited}
        model = {"layout": [{"root": "r", "occurrence": "o"}], "occurrences": {
            "o": {"series": "25-07", "graph_tokens": ["髖"], "transliterations": {"r": root}},
        }}
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {"tect": ["宀"]},
                  "expected_default_candidates": 1, "additions": {}, "missing_evidence": {},
                  "convergences": {}, "position_review": {
                      "r": ["25-07 髖", root_anchor(inherited), "tect˸", "tect·", "Inherited from 寬."],
                  }}
        registry = {"items": [{"graph_raw": "宀", "abbreviation": "tect"},
                              {"graph_raw": "骨", "abbreviation": "oss"}]}
        revised, report = apply_batch(model, registry, policy, {"髖": ["⿰骨寬"]})
        self.assertEqual(graphic_transliteration(revised["occurrences"]["o"]["transliterations"]["r"]),
                         inherited.replace("tect˸", "tect·"))
        self.assertEqual(report["counts"]["default"], {"implemented": 1})
        root["text"] += "₂"
        with self.assertRaisesRegex(ValueError, "Stale reviewed positional layer"):
            apply_batch(model, registry, policy, {})

    def test_exact_prefix_addition_to_a_bare_graphic_base(self):
        inherited = r"la\textsubscript{2}"
        model = {"layout": [{"graph": "o"}, {"occurrence": "o", "root": "r"}], "readings": {},
                 "occurrences": {"o": {"series": "18-09", "graph_tokens": ["竾"],
                                       "graphic_expression": "竾",
                                       "transliterations": {"r": {"prefix": r"\large{", "text": inherited}}}}}
        decision = ["18-09 竾", root_anchor(inherited), "", "bamb·", "The bamboo instrument.", "add_prefix"]
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {}, "position_review": {"r": decision}}
        registry = {"items": [{"graph_raw": "竹", "abbreviation": "bamb"}]}
        revised, _ = apply_batch(model, registry, policy, {})
        self.assertEqual(graphic_transliteration(revised["occurrences"]["o"]["transliterations"]["r"]),
                         r"\textsuperscript{bamb·}" + inherited)
        self.assertEqual(replay(revised), replay(model))
        layered = inherited + r"\textsuperscript{·bamb}"
        model["occurrences"]["o"]["transliterations"]["r"]["text"] = layered
        decision[1] = root_anchor(layered)
        with self.assertRaisesRegex(ValueError, "Stale reviewed positional layer"):
            apply_batch(model, registry, policy, {})

    def test_batch_defaults_preserve_phonetics_and_require_graphic_evidence(self):
        manifest = Path(__file__).resolve().parents[1] / "data/editorial/graphic_pass1_batch2.json"
        defaults = json.loads(manifest.read_text(encoding="utf-8"))["default_prefixes"]
        cases = [
            ("cla", "囗", "固", "⿴囗古"), ("herb", "艹", "苟", "⿱艹句"),
            ("bamb", "⺮", "笱", "⿱⺮句"), ("tect", "宀", "室", "⿱宀至"),
            ("infirm", "疒", "痣", "⿸疒志"), ("pluv", "雨", "雹", "⿱雨包"),
            ("cav", "穴", "窌", "⿱穴卯"),
        ]
        model = {"layout": [], "occurrences": {}}
        registry = {"items": [{"graph_raw": "木", "abbreviation": "arb"}]}
        ids = {}
        for label, component, graph, decomposition in cases:
            ids[graph] = [decomposition]
            registry["items"].append({"graph_raw": component, "abbreviation": label})
            for witness, token in (("matching", graph), ("absent", "凡")):
                oid = f"{label}-{witness}"
                raw = rf"\textsuperscript{{arb·}}\textsuperscript{{{label}˸}}k\textoverset{{b}}{{a}}₂"
                model["layout"].append({"root": oid, "occurrence": oid})
                model["occurrences"][oid] = {"series": "00-00", "graph_tokens": [token],
                                             "transliterations": {oid: {"text": raw}}}
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": defaults,
                  "expected_default_candidates": len(model["layout"]), "additions": {},
                  "missing_evidence": {}, "convergences": {}}
        revised, report = apply_batch(model, registry, policy, ids)
        self.assertEqual(report["counts"]["default"], {"implemented": len(cases), "unresolved": len(cases)})
        for oid, occurrence in revised["occurrences"].items():
            label, witness = oid.split("-")
            raw = model["occurrences"][oid]["transliterations"][oid]["text"]
            expected = raw.replace(label + "˸", label + "·") if witness == "matching" else raw
            with self.subTest(label=label, witness=witness):
                self.assertEqual(graphic_transliteration(occurrence["transliterations"][oid]), expected)

    def test_occurrence_disposition_does_not_add_a_root_or_transfer_to_other_occurrences(self):
        model = {"layout": [{"graph": "a"}, {"reading": "ra"}, {"graph": "b"}, {"reading": "rb"}],
                 "readings": {"ra": {"occurrence": "a", "transcription": "tuwṅ"},
                              "rb": {"occurrence": "b", "transcription": "tuwṅ"}},
                 "occurrences": {"a": {"series": "12-06", "graph_tokens": ["凍"]},
                                 "b": {"series": "12-01", "graph_tokens": ["凍"]}}}
        decision = {"target": "12-06 凍", "transcription": "tuwṅ", "status": "comparative",
                    "evidence": "Comparison under 冬, not a graphic derivative."}
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "anchored_additions": {"ra": decision}}
        for status in ("comparative", "scholarly_hold"):
            with self.subTest(status=status):
                decision["status"] = status
                revised, report = apply_batch(model, {"items": []}, policy, {})
                self.assertEqual(revised, model | {"graphic_inventory": []})
                self.assertEqual([item["status"] for item in report["missing_roots"]], [status, "unresolved"])
        decision["target"] = "12-01 凍"
        with self.assertRaisesRegex(ValueError, "Stale graphic omission anchor"):
            apply_batch(model, {"items": []}, policy, {})

    def test_reading_tranche_can_print_its_registered_determiner(self):
        model = {"layout": [{"graph": "o"}, {"reading": "r"}],
                 "readings": {"r": {"occurrence": "o", "transcription": "giuX"}},
                 "occurrences": {"o": {"series": "01-19", "graph_tokens": ["image:U+29C24.png"]}}}
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "anchored_inventory_additions": ["libat"],
                  "anchored_additions": {"r": ["01-19 image:U+29C24.png", "giuX", "ka·libat", "Libation layer."]}}
        registry = {"items": [{"graph_raw": "鬯", "abbreviation": "libat", "expanded_latin": "libatio"}]}
        revised, _ = apply_batch(model, registry, policy, {})
        self.assertEqual(graphic_inventory_rows(revised), [r"\item 鬯 \textbf{libat} libatio"])

    def test_scoped_paw_layer_prints_its_scope_and_cannot_be_used_elsewhere(self):
        inherited = r"per\textsuperscript{˸ager}"
        model = {"layout": [{"graph": "o"}, {"occurrence": "o", "root": "r"}], "readings": {},
                 "occurrences": {"o": {"series": "24-54", "graph_tokens": ["番"],
                                       "transliterations": {"r": {"text": inherited}}}}}
        policy = {"graphic_inventory_additions": ["plant"], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "position_review": {"r": ["24-54 番", root_anchor(inherited), "˸ager", "·plant", "Paw pad."]}}
        registry = {"items": [{"graph_raw": "田", "abbreviation": "plant", "expanded_latin": "planta",
                               "scope": "only_in", "only_in": ["番"]}]}
        revised, _ = apply_batch(model, registry, policy, {})
        self.assertEqual(graphic_inventory_rows(revised), [r"\item 田 \textbf{plant} planta --- (only in 番)"])
        registry["items"][0]["only_in"] = ["甫"]
        with self.assertRaisesRegex(ValueError, "Out-of-scope semantic label plant"):
            apply_batch(model, registry, policy, {})

    def test_registered_furnace_label_replaces_field_without_counting_punctuation(self):
        inherited = r"ra₃\textsuperscript{·ager}"
        model = {"layout": [{"graph": "o"}, {"occurrence": "o", "root": "r"}], "readings": {},
                 "occurrences": {"o": {"series": "01-51", "graph_tokens": ["盧"],
                                       "transliterations": {"r": {"text": inherited}}}}}
        decision = ["01-51 盧", root_anchor(inherited), "·ager", "·forn", "Furnace, not field."]
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {}, "position_review": {"r": decision}}
        registry = {"items": [{"graph_raw": "田", "abbreviation": "forn", "expanded_latin": "forn(us)",
                               "scope": "only_in", "only_in": ["盧"]}]}
        revised, audit = apply_batch(model, registry, policy, {})
        self.assertEqual(graphic_transliteration(revised["occurrences"]["o"]["transliterations"]["r"]),
                         r"ra₃\textsuperscript{·forn}")
        self.assertEqual(audit["counts"]["label"], {"implemented": 1})
        self.assertEqual(audit["positional_changes"], {"notation_only": 0, "with_label_change": 0})
        registry["items"][0]["only_in"] = ["甫"]
        with self.assertRaisesRegex(ValueError, "Out-of-scope semantic label forn"):
            apply_batch(model, registry, policy, {})

    def test_reviewed_outer_layer_preserves_the_phonetic_and_existing_inner_layer(self):
        inherited = r"s\textoverset{a}{o}ṅ\textsuperscript{·cor}"
        model = {"layout": [{"graph": "o"}, {"occurrence": "o", "root": "r"}], "readings": {},
                 "occurrences": {"o": {"series": "12-19", "graph_tokens": ["聰"],
                                       "transliterations": {"r": {"text": inherited}}}}}
        decision = ["12-19 聰", root_anchor(inherited), "·cor", "aur·", "Ear outside 悤.", "add_prefix"]
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {}, "position_review": {"r": decision}}
        registry = {"items": [{"graph_raw": "耳", "abbreviation": "aur"},
                               {"graph_raw": "心", "abbreviation": "cor"}]}
        revised, audit = apply_batch(model, registry, policy, {})
        self.assertEqual(graphic_transliteration(revised["occurrences"]["o"]["transliterations"]["r"]),
                         r"\textsuperscript{aur·}" + inherited)
        self.assertEqual(audit["counts"]["outer_layer"], {"implemented": 1})
        decision[1] = root_anchor("soṅ")
        with self.assertRaisesRegex(ValueError, "Stale reviewed positional layer"):
            apply_batch(model, registry, policy, {})

    def test_graphic_only_heads_report_references_without_copying_values(self):
        root = {"transliterations": {"r": {"text": "ka"}}}
        model = {
            "layout": [
                {"graph": "a"}, {"graph": "b"}, {"graph": "c"},
                {"graph": "d"}, {"reading": "rd"}, {"graph": "e"},
            ],
            "readings": {"rd": {"occurrence": "d", "transcription": "ka"}},
            "occurrences": {
                "a": {"series": "01-01", "graph_tokens": ["古"], "role": "head", **root},
                "b": {"series": "01-01", "graph_tokens": ["古"], "role": "subordinate_phonetic"},
                "c": {"series": "02-01", "graph_tokens": ["古"], "role": "head"},
                "d": {"series": "03-01", "graph_tokens": ["古"], "role": "head"},
                "e": {"series": "03-01", "graph_tokens": ["古"], "role": "member"},
            },
        }
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "graphic_only_review": {"b": ["01-01 古", None, "inherited_shared", "Repeated heading."]}}
        revised, report = apply_batch(model, {"items": []}, policy, {})
        self.assertEqual([row["occurrence"] for row in report["missing_roots"]], ["d"])
        self.assertEqual(
            [(row["occurrence"], row["same_series_rooted_occurrences"])
             for row in report["graphic_only_heads"]],
            [("b", ["a"]), ("c", [])],
        )
        self.assertEqual(revised["layout"], model["layout"])
        self.assertEqual(revised["occurrences"], model["occurrences"])
        self.assertEqual([row["status"] for row in report["graphic_only_heads"]], ["inherited_shared", "unreviewed"])
        policy["graphic_only_review"]["b"][1] = 1
        with self.assertRaisesRegex(ValueError, "Stale graphic-only heading"):
            apply_batch(model, {"items": []}, policy, {})

    def test_scoped_port_leaves_phonetic_value_and_outer_semantic_layer_intact(self):
        inherited = r"\textsuperscript{hom·}{\textsuperscript{port˸}}k\textoverset{b}{a}ṅ₂"
        root = {"text": inherited, "graphic_presentation": {
            "decision": "GT-001", "inherited": "port˸", "separator": "·",
        }}
        self.assertEqual(graphic_transliteration(root), inherited.replace("port˸", "port·"))
        self.assertEqual(root["text"], inherited)

    def test_exact_inner_layer_edit_preserves_the_scoped_gate_decision(self):
        inherited = r"\textsuperscript{port˸}\textsuperscript{ser˸}kon"
        root = {"text": inherited, "graphic_presentation": {
            "decision": "GT-001", "inherited": "port˸", "separator": "·",
        }}
        model = {"layout": [{"root": "r", "occurrence": "o"}], "occurrences": {
            "o": {"series": "25-09", "graph_tokens": ["關"], "transliterations": {"r": root}},
        }}
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "position_review": {
                      "r": ["25-09 關", root_anchor(inherited), "ser˸", "ser·", "Abbreviated silk."],
                  }}
        registry = {"items": [{"graph_raw": "門", "abbreviation": "port"},
                              {"graph_raw": "絲", "abbreviation": "ser"}]}
        revised, report = apply_batch(model, registry, policy, {})
        edited = revised["occurrences"]["o"]["transliterations"]["r"]
        self.assertEqual(graphic_transliteration(edited), inherited.replace("˸", "·"))
        self.assertEqual(edited["text"], inherited)
        self.assertEqual(report["positional_changes"], {"notation_only": 1, "with_label_change": 0})

        policy["explicit_edits"]["25-09 關"] = ["port·", "ser·", "Overwrite gate."]
        with self.assertRaisesRegex(ValueError, "Overlapping decision batches"):
            apply_batch(model, registry, policy, {})

    def test_graphic_layer_relocation_preserves_the_base_and_other_layers(self):
        inherited = r"\textsuperscript{囧˸}\textsuperscript{cor·}m\textoverset{a}{a}ṅ₂"
        model = {
            "layout": [{"root": "r", "occurrence": "o"}], "readings": {},
            "occurrences": {"o": {"series": "03-68", "graph_tokens": ["盟"],
                                  "transliterations": {"r": {"text": inherited}}}},
        }
        registry = {"items": [{"graph_raw": "皿", "abbreviation": "vas", "expanded_latin": "vas"},
                              {"graph_raw": "心", "abbreviation": "cor", "expanded_latin": "cor"}]}
        relocation = {"root": "r", "anchor": root_anchor(inherited), "placement": "suffix"}
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {"03-68 盟": "Held."},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "han_review": {"replacements": {"03-68 盟": ["囧˸", "·vas", "Received layer.", relocation]}}}
        revised, _ = apply_batch(model, registry, policy, {})
        root = revised["occurrences"]["o"]["transliterations"]["r"]
        self.assertEqual(graphic_transliteration(root),
                         r"\textsuperscript{cor·}m\textoverset{a}{a}ṅ₂\textsuperscript{·vas}")
        self.assertEqual(root["text"], inherited)
        reordered = r"m\textoverset{a}{a}ṅ₂\textsuperscript{囧˸}"
        with self.assertRaisesRegex(ValueError, "Invalid graphic superscript relocation"):
            graphic_transliteration({"text": reordered, "graphic_presentation": {
                **root["graphic_presentation"], "anchor": root_anchor(reordered),
            }})
        relocation["root"] = "another-root"
        with self.assertRaisesRegex(ValueError, "Stale reviewed Han relocation"):
            apply_batch(model, registry, policy, {})

    def test_inherited_or_unreviewed_presentation_is_unchanged(self):
        for text in (r"\textsuperscript{sol˸}kuyr", r"\textsuperscript{port˸}raṅ",
                     r"myn\textsuperscript{˸aur}"):
            self.assertEqual(graphic_transliteration({"text": text}), text)

    def test_partial_base_completion_does_not_duplicate_a_literal_base(self):
        inherited = r"\textsuperscript{aur·}"
        closing = {"kind": "legacy_presentation", "literal": "},\n"}
        already_printed = {"kind": "legacy_presentation", "literal": "qa},\n"}
        model = {
            "layout": [
                {"root": "r", "occurrence": "a"}, closing,
                {"root": "s", "occurrence": "b"}, already_printed,
            ],
            "occurrences": {
                "a": {"series": "01-34", "graph_tokens": ["耶"], "transliterations": {"r": {"text": inherited}}},
                "b": {"series": "01-47", "graph_tokens": ["耶"], "transliterations": {"s": {"text": inherited}}},
            },
        }
        registry = {"items": [{"graph_raw": "耳", "abbreviation": "aur"}]}
        decision = ["01-34 耶", root_anchor(inherited), "qa", "Same attested question particle."]
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {}, "base_completions": {"r": decision}}
        revised, report = apply_batch(model, registry, policy, {})
        self.assertEqual(revised["layout"], model["layout"])
        root = revised["occurrences"]["a"]["transliterations"]["r"]
        self.assertEqual(root["text"], inherited)
        self.assertEqual(graphic_transliteration(root), inherited + "qa")
        self.assertEqual([row["status"] for row in report["determiner_only_roots"]], ["completed", "inherited_base"])
        decision[2] = r"\input{book}"
        with self.assertRaisesRegex(ValueError, "invalid graphic base completion"):
            apply_batch(model, registry, policy, {})
        decision[2] = "qa"
        model["layout"][1] = already_printed
        with self.assertRaisesRegex(ValueError, "Stale or overlapping graphic base completion"):
            apply_batch(model, registry, policy, {})

    def test_exact_position_can_relocate_but_not_rename_a_determiner(self):
        inherited = r"\textsuperscript{mon˸}ṅym"
        model = {
            "layout": [{"root": "r", "occurrence": "o"}], "readings": {},
            "occurrences": {"o": {"series": "38-10", "graph_tokens": ["嵒"],
                                  "transliterations": {"r": {"text": inherited}}}},
        }
        registry = {"items": [{"graph_raw": "山", "abbreviation": "mon", "expanded_latin": "mons"},
                              {"graph_raw": "石", "abbreviation": "lap", "expanded_latin": "lapis"}]}
        position = ["38-10 嵒", root_anchor(inherited), "mon˸", "·mon", "Lower mountain.", "suffix"]
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "position_review": {"r": position}}
        revised, _ = apply_batch(model, registry, policy, {})
        root = revised["occurrences"]["o"]["transliterations"]["r"]
        self.assertEqual(graphic_transliteration(root), r"ṅym\textsuperscript{·mon}")
        self.assertEqual(root["text"], inherited)
        position[3] = "·lap"
        with self.assertRaisesRegex(ValueError, "Invalid reviewed positional relocation"):
            apply_batch(model, registry, policy, {})

    def test_exact_vessel_relocation_keeps_the_overset_and_other_suffix(self):
        inherited = r"p\textoverset{a}{o}p₂\textsuperscript{·av}\textsuperscript{˸vas}"
        model = {
            "layout": [{"root": "r", "occurrence": "o"}], "readings": {},
            "occurrences": {"o": {"series": "35-20", "graph_tokens": ["𥁔"],
                                  "transliterations": {"r": {"text": inherited}}}},
        }
        registry = {"items": [{"graph_raw": "皿", "abbreviation": "vas", "expanded_latin": "vas"},
                              {"graph_raw": "鳥", "abbreviation": "av", "expanded_latin": "avis"}]}
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "position_review": {"r": ["35-20 𥁔", root_anchor(inherited), "˸vas", "vas·",
                                              "Vessel on the left.", "prefix"]}}
        revised, _ = apply_batch(model, registry, policy, {})
        root = revised["occurrences"]["o"]["transliterations"]["r"]
        self.assertEqual(root["text"], inherited)
        self.assertEqual(graphic_transliteration(root),
                         r"\textsuperscript{vas·}p\textoverset{a}{o}p₂\textsuperscript{·av}")
        root["text"] += r"\textsuperscript{·or}"
        root["graphic_presentation"]["anchor"] = root_anchor(root["text"])
        with self.assertRaisesRegex(ValueError, "Invalid graphic superscript relocation"):
            graphic_transliteration(root)

    def test_historical_graphic_comparison_is_not_a_lexical_surface(self):
        inherited = r"{\textsuperscript{herb:}}ray"
        occurrences = {
            "buy": {"series": "18-03", "graph_tokens": ["買"], "transliterations": {
                "old": {"text": inherited, "prefix": r"\large{"}}},
            "vine": {"series": "18-03", "graph_tokens": ["蘿"], "transliterations": {
                "live": {"text": inherited, "prefix": r"\large{"}}},
        }
        registry = {"works": {}, "items": [{"graph_raw": "艸", "abbreviation": "herb", "expanded_latin": "herba"}]}
        model = {"series": {}, "readings": {}, "occurrences": occurrences,
                 "layout": [{"literal": "\\begin{document}\n"},
                            {"root": "old", "occurrence": "buy"}, {"root": "live", "occurrence": "vine"}]}
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {"herb": "艸"}, "expected_default_candidates": 2,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "position_review": {"old": ["18-03 買", root_anchor(inherited), "herb:", None,
                                               "Quoted comparison.", "comparison"]}}
        revised, report = apply_batch(model, registry, policy, {"蘿": ["⿱艸羅"]})
        self.assertEqual(replay(revised), replay(model))
        self.assertEqual(report["counts"]["comparison"], {"historical_only": 1})
        self.assertFalse(report["remaining_colon_layers"])
        rendered = render_semantic(revised, registry)
        quoted = rf"\dicttranslitcomparison{{{inherited}}}"
        self.assertIn(quoted, rendered)
        self.assertIn(r"\dicttranslit{{\textsuperscript{herb·}}ray}", rendered)
        self.assertEqual(verify_semantic_surfaces(revised, registry, rendered),
                         {"translit": 1, "translitcomparison": 1})
        with self.assertRaisesRegex(ValueError, "differs from the inventory"):
            verify_semantic_surfaces(revised, registry, rendered.replace(quoted, rf"\dicttranslit{{{inherited}}}"))

        with_readings = {
            **model,
            "readings": {"r1": {"occurrence": "buy"}, "r2": {"occurrence": "vine"}},
            "layout": [
                {"graph": "buy"}, {"root": "old", "occurrence": "buy"}, {"reading": "r1"},
                {"graph": "vine"}, {"root": "live", "occurrence": "vine"}, {"reading": "r2"},
            ],
        }
        _, readings_report = apply_batch(with_readings, registry, policy, {"蘿": ["⿱艸羅"]})
        self.assertEqual(readings_report["historical_only_readings"], [
            {"occurrence": "buy", "key": "18-03 買", "evidence": "Quoted comparison."},
        ])
        self.assertFalse(readings_report["missing_roots"])
        occurrences["buy"]["transliterations"]["other"] = {"text": "may"}
        with_readings["layout"].insert(2, {"root": "other", "occurrence": "buy"})
        _, readings_report = apply_batch(with_readings, registry, policy, {"蘿": ["⿱艸羅"]})
        self.assertFalse(readings_report["historical_only_readings"])
        del occurrences["buy"]["transliterations"]["other"]

        ordinary = inherited.replace("herb:", "herb·")
        occurrences["buy"]["transliterations"]["old"]["text"] = ordinary
        policy["expected_default_candidates"] = 1
        policy["position_review"]["old"][1:3] = [root_anchor(ordinary), "herb·"]
        revised, report = apply_batch(model, registry, policy, {"蘿": ["⿱艸羅"]})
        self.assertIn(rf"\dicttranslitcomparison{{{ordinary}}}", render_semantic(revised, registry))
        self.assertEqual(report["counts"]["comparison"], {"historical_only": 1})
        self.assertEqual(replay(revised), replay(model))

        han = inherited.replace("herb:", "艸:")
        occurrences["buy"]["transliterations"]["old"]["text"] = han
        policy["han_hold"] = {"18-03 買": "Literal graphic identity does not establish a determiner."}
        policy["position_review"]["old"][1:3] = [root_anchor(han), "艸:"]
        revised, report = apply_batch(model, registry, policy, {"蘿": ["⿱艸羅"]})
        self.assertIn(rf"\dicttranslitcomparison{{{han}}}", render_semantic(revised, registry))
        self.assertEqual(report["counts"]["han"], {"historical_only": 1})
        self.assertEqual(replay(revised), replay(model))

        han = r"ray\textsuperscript{·艸}"
        occurrences["buy"]["transliterations"]["old"]["text"] = han
        policy["position_review"]["old"] = ["18-03 買", root_anchor(han), "·艸", "", "Net, not grass."]
        revised, report = apply_batch(model, registry, policy, {"蘿": ["⿱艸羅"]})
        self.assertIn(r"\dicttranslit{ray}", render_semantic(revised, registry))
        self.assertEqual(report["counts"]["han"], {"removed": 1})
        self.assertEqual(replay(revised), replay(model))

    def test_graphic_commentary_supersedes_stale_public_wording_only(self):
        inherited = "Leave this graphic display unfilled."
        model = {"series": {}, "readings": {}, "occurrences": {},
                 "layout": [{"literal": "\\begin{document}\n"}, {"series_note": "n"}],
                 "notes": {"n": {"text": inherited, "kind": "published_series_commentary",
                                 "disposition": "public", "clauses": [
                                     {"id": "c", "start": 0, "end": len(inherited), "original": inherited,
                                      "kind": "editorial_instruction_with_public_explanation",
                                      "public": "No graphic value assigned."}]}}}
        decision = ["n", "c", inherited, "No graphic value assigned.",
                    "The graphic value follows the rounded form.", "Source-backed restoration."]
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "anchored_commentary": [decision]}
        registry = {"works": {}, "items": []}
        revised, _ = apply_batch(model, registry, policy, {})
        self.assertIn(r"\dictcommentary{The graphic value follows the rounded form.}",
                      render_semantic(revised, registry))
        self.assertEqual(replay(revised), replay(model))
        decision[3] = "Unrelated wording."
        with self.assertRaisesRegex(ValueError, "Stale graphic commentary decision"):
            apply_batch(model, registry, policy, {})

    def test_legacy_suffix_removal_preserves_compatibility_and_the_numbered_base(self):
        inherited = r"{\textsuperscript{:tu}}}," + "\n"
        occurrence = {"series": "19-16", "graph_tokens": ["隳"],
                      "transliterations": {"r": {"text": "loy₂", "prefix": r"\large{"}}}
        model = {"series": {}, "readings": {}, "occurrences": {"o": occurrence},
                 "layout": [{"literal": "\\begin{document}\n{"},
                            {"root": "r", "occurrence": "o"},
                            {"kind": "legacy_presentation", "literal": inherited}]}
        decision = ["19-16 隳", root_anchor("loy₂"), root_anchor(inherited), "suffix", ":tu", "", "Not 爾."]
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "legacy_layer_edits": {"r": decision}}
        registry = {"works": {}, "items": []}
        revised, report = apply_batch(model, registry, policy, {})
        self.assertIn(r"{\dicttranslit{loy₂}},", render_semantic(revised, registry))
        self.assertEqual(replay(revised), replay(model))
        self.assertEqual(report["counts"]["legacy_layer"], {"implemented": 1})
        model["layout"][-1]["literal"] = inherited.replace(":tu", ":cor")
        with self.assertRaisesRegex(ValueError, "Stale reviewed legacy layer"):
            apply_batch(model, registry, policy, {})

    def test_legacy_prefix_normalization_preserves_comment_and_root(self):
        inherited = "\t%zha1\n" + r"{{\textsuperscript{magn:}}"
        occurrence = {"series": "18-08", "graph_tokens": ["奓"],
                      "transliterations": {"r": {"text": "lay", "prefix": r"\large{"}}}
        model = {"series": {}, "readings": {}, "occurrences": {"o": occurrence},
                 "layout": [{"literal": "\\begin{document}\n"},
                            {"kind": "legacy_presentation", "literal": inherited},
                            {"root": "r", "occurrence": "o"}, {"literal": "},\n"}]}
        decision = ["18-08 奓", root_anchor("lay"), root_anchor(inherited),
                    "prefix", "magn:", "magn·", "Written 大."]
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "legacy_layer_edits": {"r": decision}}
        registry = {"works": {}, "items": [{"graph_raw": "大", "abbreviation": "magn"}]}
        revised, _ = apply_batch(model, registry, policy, {})
        self.assertIn("%zha1\n" + r"{{\textsuperscript{magn·}}\dicttranslit{lay}},",
                      render_semantic(revised, registry))
        self.assertEqual(replay(revised), replay(model))
        decision[5] = None
        revised, report = apply_batch(model, registry, policy, {})
        self.assertIn(inherited + r"\dicttranslit{lay}", render_semantic(revised, registry))
        self.assertEqual(report["counts"]["legacy_layer"], {"unresolved": 1})
        decision[5] = ""
        model["occurrences"]["sick"] = {"series": "18-08", "graph_tokens": ["痑"],
                                        "transliterations": {"s": {"text": "lay", "prefix": r"\large{"}}}
        model["layout"].extend([
            {"kind": "legacy_presentation", "literal": "\t%duo3\n" + r"{{\textsuperscript{infirm·}}"},
            {"root": "s", "occurrence": "sick"}, {"literal": "},\n"},
        ])
        revised, report = apply_batch(model, registry, policy, {})
        self.assertIn("%zha1\n" + r"{\dicttranslit{lay}},", render_semantic(revised, registry))
        self.assertIn(r"{{\textsuperscript{infirm·}}\dicttranslit{lay}},", render_semantic(revised, registry))
        self.assertEqual(report["counts"]["legacy_layer"], {"implemented": 1})
        self.assertEqual(replay(revised), replay(model))

    def test_exact_removal_rejects_erasing_the_entire_graphic_value(self):
        inherited = r"r\textoverset{b}{y}m₂\textsuperscript{˸spirit}"
        root = {"text": inherited, "graphic_presentation": {
            "decision": "GT-008", "anchor": root_anchor(inherited), "edits": [["˸spirit", ""]],
        }}
        self.assertEqual(graphic_transliteration(root), r"r\textoverset{b}{y}m₂")
        for value in (r"\textsuperscript{˸spirit}", inherited + r"\textsuperscript{·gran}"):
            root["text"] = value
            root["graphic_presentation"]["anchor"] = root_anchor(value)
            with self.assertRaisesRegex(ValueError, "Invalid graphic superscript replacement"):
                graphic_transliteration(root)

    def test_remaining_colon_queue_distinguishes_holds_retained_and_unscreened_layers(self):
        inherited = r"\textsuperscript{mon˸}ryp\textsuperscript{˸or}"
        model = {
            "layout": [{"root": rid, "occurrence": "o"} for rid in ("keep", "hold", "fix")],
            "readings": {},
            "occurrences": {"o": {"series": "37-02", "graph_tokens": ["岌"],
                                  "transliterations": {rid: {"text": inherited}
                                                       for rid in ("keep", "hold", "fix")}}},
        }
        registry = {"items": [{"graph_raw": "山", "abbreviation": "mon", "expanded_latin": "mons"},
                              {"graph_raw": "口", "abbreviation": "or", "expanded_latin": "oris"}]}
        anchor = root_anchor(inherited)
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "position_review": {
                      "keep": ["37-02 岌", anchor, "mon˸", "mon:", "Distinguish lateral graph."],
                      "hold": ["37-02 岌", anchor, "mon˸", None, "Component uncertain."],
                      "fix": [
                          ["37-02 岌", anchor, "mon˸", "mon·", "Ordinary prefix."],
                          ["37-02 岌", anchor, "˸or", "·or", "Ordinary suffix."],
                      ],
                  }}
        revised, report = apply_batch(model, registry, policy, {})
        fixed = revised["occurrences"]["o"]["transliterations"]["fix"]
        self.assertEqual(fixed["text"], inherited)
        self.assertEqual(graphic_transliteration(fixed), r"\textsuperscript{mon·}ryp\textsuperscript{·or}")
        self.assertEqual(report["remaining_colon_counts"], {"retained": 1, "held": 1, "unreviewed": 2})
        self.assertEqual(report["positional_changes"], {"notation_only": 3, "with_label_change": 0})
        self.assertEqual(
            [(row["root"], row["index"], row["layer"], row["status"]) for row in report["remaining_colon_layers"]],
            [("keep", 0, "mon:", "retained"), ("keep", 1, "˸or", "unreviewed"),
             ("hold", 0, "mon˸", "held"), ("hold", 1, "˸or", "unreviewed")],
        )
        policy["position_review"]["keep"][3] = "mon˸"
        revised, report = apply_batch(model, registry, policy, {})
        self.assertEqual(revised["occurrences"]["o"]["transliterations"]["keep"], {"text": inherited})
        self.assertEqual(report["remaining_colon_layers"][0]["status"], "retained")
        self.assertEqual(report["positional_changes"]["notation_only"], 2)
        decisions = policy["position_review"]["fix"]
        decisions.append(decisions[0])
        with self.assertRaisesRegex(ValueError, "duplicate graphic position layers"):
            apply_batch(model, registry, policy, {})

    def test_decision_manifests_reject_duplicate_readings_and_nested_anchors(self):
        cases = [
            ('{"reading-a": ["first"], "reading-a": ["second"]}', "reading-a"),
            ('{"provisional_roots": {"root-a": ["first"], "root-a": ["second"]}}', "root-a"),
        ]
        with TemporaryDirectory() as directory:
            manifest = Path(directory) / "decisions.json"
            for content, key in cases:
                with self.subTest(key=key):
                    manifest.write_text(content, encoding="utf-8")
                    with self.assertRaisesRegex(ValueError, rf"Duplicate graphic decision key in decisions\.json: {key}"):
                        read_decisions(manifest)

    def test_exact_provisional_root_replacement_cannot_overwrite_an_established_root(self):
        inherited = r"xx\textoverset{x}{x}"
        model = {"layout": [{"root": "r", "occurrence": "o"}], "occurrences": {
            "o": {"series": "10-23", "graph_tokens": ["俞"], "transliterations": {"r": {"text": inherited}}},
        }}
        policy = {"graphic_inventory_additions": [], "explicit_edits": {}, "han_hold": {},
                  "han_overrides": {}, "default_prefixes": {}, "expected_default_candidates": 0,
                  "additions": {}, "missing_evidence": {}, "convergences": {},
                  "provisional_roots": {"r": ["10-23 俞", root_anchor(inherited), "lo₂", "Level assent."]}}
        revised, report = apply_batch(model, {"items": []}, policy, {})
        root = revised["occurrences"]["o"]["transliterations"]["r"]
        self.assertEqual(root["text"], inherited)
        self.assertEqual(graphic_transliteration(root), "lo₂")
        self.assertEqual(report["counts"]["provisional_root"], {"implemented": 1})
        model["occurrences"]["o"]["transliterations"]["r"]["text"] = "lo"
        policy["provisional_roots"]["r"][1] = root_anchor("lo")
        with self.assertRaisesRegex(ValueError, "provisional-root decision"):
            apply_batch(model, {"items": []}, policy, {})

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
