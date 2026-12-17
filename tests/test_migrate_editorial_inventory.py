import json
import sys
import tempfile
import unittest
from pathlib import Path
from subprocess import CompletedProcess
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from audit_editorial_inventory import (
    audit, commentary_wording_screen, fanqie_review, gloss_evidence_queue, screen_fanqie_sources, suffixless_fanqie_screen,
)
from migrate_editorial_inventory import TAG, commentary_clauses, gloss_evidence_digest, migrate, replay, unique_disposition_keys
from render_editorial_book import alphabetic_marker, build_release_candidate, render_semantic, verify_semantic_surfaces


class EditorialMigrationTests(unittest.TestCase):
    def test_duplicate_series_key_cannot_overwrite_reviewed_clauses(self):
        source = '{"commentary_clauses":{"01-01":[{"original":"古暮切"}],"01-01":[]}}'
        with self.assertRaisesRegex(ValueError, "Duplicate key.*01-01"):
            json.loads(source, object_pairs_hook=unique_disposition_keys)

    def test_release_requires_all_active_pdf_destinations_and_never_copies_private_records(self):
        model = {
            "format_version": 1, "baseline_ref": TAG,
            "layout": [{"literal": "\\begin{document}\n\\end{document}"}],
            "series": {"01-01": {"kind": "table"}, "01-02": {"kind": "cross_reference"},
                       "01-03": {"kind": "inactive"}},
            "notes": {"private": {"text": "Not for release"}},
        }

        def fake_pdf(document, path):
            path.write_bytes(b"PDF")

        def command_result(stdout):
            return CompletedProcess([], 0, stdout)

        with tempfile.TemporaryDirectory() as tmp, \
             patch("render_editorial_book.compile_review_pdf", side_effect=fake_pdf), \
             patch("render_editorial_book.subprocess.run") as run:
            path = Path(tmp) / "release"
            registry = {"works": {}}
            run.return_value = command_result('1  [ XYZ ] "gsc-01-01"\n1  [ XYZ ] "gsc-01-01"\n')
            with self.assertRaisesRegex(ValueError, "missing=.*01-02.*repeated=1"):
                build_release_candidate(model, registry, path)
            self.assertFalse(path.exists())
            run.side_effect = [
                command_result('1  [ XYZ ] "gsc-01-01"\n2  [ XYZ ] "gsc-01-02"\n'),
                command_result("XeTeX 1\n"),
            ]
            build_release_candidate(model, registry, path)
            self.assertEqual({file.name for file in path.iterdir()}, {"book.pdf", "book.tex", "build-metadata.json"})
            meta = json.loads((path / "build-metadata.json").read_text())
            self.assertEqual(meta["active_series_destinations"], 2)
            self.assertNotIn("Not for release", (path / "book.tex").read_text())
            with self.assertRaises(FileExistsError):
                build_release_candidate(model, registry, path)

    def test_round_trip_distinguishes_repeated_graphs_and_queues_ambiguous_evidence(self):
        body = r"""\gsctarget{01-01}
\paragraph{\textoversetlarge{01-01}{\huge{古}}}
{\large{ka}},
\textit{kuX} ‘of old; formerly; ancient’;
\begin{itemize}[noitemsep]
\item {\Large{固}}
故
\textit{kuH} ‘cause’;
\end{itemize}
故
\textit{kuH} ‘cause’;
\par A historical comparison, not another \textit{kuX} reading.
"""
        document = "\\pilotentry{%\n" + body + "}\n\\end{spacing}\n"
        manifest = {"entries": [{"gsc_id": "01-01", "kind": "integrated_entry", "rendered_latex": body}]}
        ledger = {"01-01": {"active_document_plan": "yes", "series_reconciliation": "complete", "notes": ""}}
        source = {"work": "廣韻", "location": "古暮切"}
        effective = [{
            "id": "01-01",
            "curated_entry": {"proposed_additions": [
                {"character": "古", "reading_glosses": [
                    {"status": "approved", "reading": "kuX", "english": "of old; formerly", "source": source}]},
                {"character": "故", "reading_glosses": [
                    {"status": "approved", "reading": "kuH", "english": "cause", "source": source}]},
            ]},
        }]
        registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_text())
        model = migrate(document, manifest, ledger, effective, registry)
        self.assertEqual(replay(model), document)
        occurrences = model["occurrences"]
        repeats = [g for g in occurrences.values() if g["graph_tokens"] == ["故"]]
        self.assertEqual(len(repeats), 2)
        self.assertNotEqual(repeats[0]["parent"], repeats[1]["parent"])
        self.assertEqual(occurrences[repeats[0]["parent"]]["graph_tokens"], ["固"])
        self.assertEqual(occurrences[repeats[1]["parent"]]["graph_tokens"], ["古"])
        self.assertEqual(len(model["readings"]), 3)
        attestation, = model["attestations"].values()
        self.assertEqual(attestation["transmitted_fanqie"], "古暮切")
        self.assertEqual(attestation["verification"], "specified_unverified")
        unresolved, = model["exceptions"]
        self.assertEqual(unresolved["graph"], "故")
        self.assertEqual(unresolved["match_count"], 2)
        coverage = audit(model)
        row = coverage["chapters"]["01"]
        self.assertEqual(row["reading_gloss_status"], {"present": 3})
        self.assertEqual(row["distinct_inventory"]["graphic_token_sequence_reading_pairs"], 2)
        self.assertEqual(coverage["attestation_records_by_work"], {"guangyun": {"specified_unverified": 1}})
        self.assertEqual(coverage["gloss_evidence_review"]["reason_counts"],
                         {"multiple_reading_displays_match_gloss": 1})
        duplicate = {**unresolved, "evidence": {**unresolved["evidence"], "id": "duplicated-approval"}}
        model["exceptions"] = [
            duplicate,
            {**duplicate, "locator": "canonical_reading_glosses/0"},
            {**duplicate, "locator": "inherited_reading_decisions/0/readings/0", "source_block": "other"},
        ]
        self.assertEqual(gloss_evidence_queue(model)["review_items"], 2)
        model["exceptions"].pop()
        item, = gloss_evidence_queue(model)["items"]
        self.assertEqual(len(item["candidate_readings"]), 2)
        self.assertEqual(len(item["locators"]), 2)

        ledger_reading_lines = sorted(model["readings"][rid]["provenance"]["baseline_line"]
                                      for rid in item["candidate_readings"])
        repeated = {"baseline_ref": TAG, "repeated_gloss_displays": {"01-01": [{
            "graph": "故", "reading": "kuH", "approval_sha256": gloss_evidence_digest(unresolved["evidence"]),
            "lines": ledger_reading_lines, "locators": [unresolved["locator"]],
        }]}}
        resolved = migrate(document, manifest, ledger, effective, registry, repeated)
        shared = [a for a in resolved["attestations"].values() if "shared_display_evidence" in a["provenance"]]
        self.assertEqual({a["reading"] for a in shared}, set(item["candidate_readings"]))
        self.assertEqual(len({a["provenance"]["shared_display_evidence"] for a in shared}), 1)
        self.assertFalse(resolved["exceptions"])
        self.assertEqual(replay(resolved), document)
        ledger_reading_lines[0] -= 1
        with self.assertRaisesRegex(ValueError, "Stale repeated gloss display"):
            migrate(document, manifest, ledger, effective, registry, repeated)

    def test_replay_reads_current_sense_by_id_instead_of_searching_legacy_text(self):
        model = {
            "layout": [{"literal": "% old\n"},
                       {"reading": "r", "italic_prefix": r"\textit{", "sense": "s", "gloss_prefix": " ‘"}],
            "readings": {"r": {"transcription": "kuX"}},
            "senses": {"s": {"english": "of old"}},
        }
        self.assertEqual(replay(model), "% old\n\\textit{kuX} ‘of old’")
        model["senses"]["s"]["english"] = "ancient"
        self.assertEqual(replay(model), "% old\n\\textit{kuX} ‘ancient’")

    def test_editing_a_reading_keeps_legacy_punctuation_but_not_legacy_spelling(self):
        model = {
            "layout": [{"literal": r"\begin{document}"},
                       {"reading": "r", "italic_prefix": r"\textit{", "italic_suffix": ";"}],
            "readings": {"r": {"transcription": "ṅa", "earliest_attestation": {"status": "not_established"}}},
            "attestations": {},
        }
        self.assertIn(r"\textit{ṅa;}", replay(model))
        model["readings"]["r"]["transcription"] = "ṅaX"
        self.assertIn(r"\textit{ṅaX;}", replay(model))
        self.assertIn(r"\dictreading{ṅaX};", render_semantic(model, {"works": {}}))

    def test_reviewed_detached_gloss_remains_editable_after_an_equation(self):
        body = r"""\gsctarget{01-22}
\paragraph{\textoversetlarge{01-22}{\huge{瓠}}}
\textit{ḫu} = {\large{ɢua}} ‘a gourd used as a flask’;
"""
        document = "\\begin{document}\n\\pilotentry{%\n" + body + "}\n\\end{spacing}\n"
        manifest = {"entries": [{"gsc_id": "01-22", "kind": "integrated_entry", "rendered_latex": body}]}
        ledger = {"01-22": {"active_document_plan": "yes", "series_reconciliation": "complete", "notes": ""}}
        registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_text())
        reviewed = {"baseline_ref": TAG, "detached_glosses": {
            "5": {"graph": "瓠", "reading": "ḫu", "english": "a gourd used as a flask"},
        }}
        model = migrate(document, manifest, ledger, [], registry, reviewed)
        self.assertEqual(replay(model), document)
        sense, = model["senses"].values()
        self.assertEqual(sense["reading"], next(iter(model["readings"])))
        sense["english"] = "a flask gourd"
        self.assertIn(r"\textit{ḫu} = {\large{ɢua}} ‘a flask gourd’;", replay(model))
        self.assertIn(r"\dictgloss{a flask gourd};", render_semantic(model, registry))

    def test_inherited_evidence_follows_its_source_block_when_displays_repeat(self):
        body = r"""\gsctarget{01-26}
\paragraph{\textoversetlarge{01-26}{\huge{雨}}}
\textit{ḫiuH} ‘fall as rain’;
"""
        document = ("\\pilotentry{%\n" + body + "}\n") * 2
        blocks = [{"gsc_id": "01-26", "kind": "integrated_entry", "rendered_latex": body,
                   "source_blocks": [{"source_block_id": f"main.tex:01-26:{i}"}]} for i in (1, 2)]
        ledger = {"01-26": {"active_document_plan": "yes", "series_reconciliation": "complete", "notes": ""}}
        source = {"work": "廣韻", "location": "王遇切"}
        records = [{"id": "01-26", "curated_entry": {"inherited_reading_decisions": [{
            "status": "approved", "source_block_id": "main.tex:01-26:2", "character": "雨",
            "readings": [{"reading": "ḫiuH", "english_gloss": "fall as rain", "source": source}],
        }]}}]
        registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_text())
        model = migrate(document, {"entries": blocks}, ledger, records, registry)
        self.assertEqual(replay(model), document)
        self.assertFalse(model["exceptions"])
        attestation, = model["attestations"].values()
        reading = model["readings"][attestation["reading"]]
        second_block = model["series"]["01-26"]["blocks"][1]["id"]
        self.assertEqual(model["occurrences"][reading["occurrence"]]["block"], second_block)

    def test_inherited_evidence_can_target_an_explicit_image_and_spelling_alias(self):
        body = r"""\gsctarget{10-10}
\paragraph{\textoversetlarge{10-10}{\includegraphics{區.png}}}
\textit{・uw} ‘a surname’;
"""
        document = "\\pilotentry{%\n" + body + "}\n\\end{spacing}\n"
        manifest = {"entries": [{"gsc_id": "10-10", "kind": "integrated_entry", "rendered_latex": body}]}
        ledger = {"10-10": {"active_document_plan": "yes", "series_reconciliation": "complete", "notes": ""}}
        records = [{"id": "10-10", "curated_entry": {"inherited_reading_decisions": [{
            "status": "approved", "character": "區",
            "readings": [{"reading": "quw", "english_gloss": "a surname",
                          "source": {"work": "廣韻", "location": "烏侯切"}}],
        }]}}]
        registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_text())
        target = {"locator": "inherited_reading_decisions/0/readings/0", "graph": "區", "reading": "quw",
                  "line": 4, "tokens": ["image:區.png"], "transcription": "・uw"}
        reviewed = {"baseline_ref": TAG, "inherited_evidence_targets": {"10-10": [target]}}
        model = migrate(document, manifest, ledger, records, registry, reviewed)
        attestation, = model["attestations"].values()
        self.assertEqual(attestation["verification"], "specified_unverified")
        self.assertEqual(model["readings"][attestation["reading"]]["transcription"], "・uw")
        self.assertEqual(replay(model), document)
        target["tokens"] = ["區"]
        with self.assertRaisesRegex(ValueError, "no unique printed target"):
            migrate(document, manifest, ledger, records, registry, reviewed)

    def test_corrected_reading_owners_preserve_existing_ids_and_hidden_graphs(self):
        body = r"""\gsctarget{10-01}
\paragraph{\textoversetlarge{10-01}{\huge{昫}}}
\textit{hiuH}; 煦
{\large{ko}},
\textit{hiuH} ‘sunshine’;
%塺
\textit{maH} ‘dust’;
"""
        document = "\\pilotentry{%\n" + body + "}\n\\end{spacing}\n"
        manifest = {"entries": [{"gsc_id": "10-01", "kind": "integrated_entry", "rendered_latex": body}]}
        ledger = {"10-01": {"active_document_plan": "yes", "series_reconciliation": "complete", "notes": ""}}
        registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_text())
        owners = {
            "4": {"series": "10-01", "graph": "煦", "previous_graph_line": 3, "previous_graph": "昫",
                  "anchor": r"\textit{hiuH}; 煦", "reason": "inline member", "readings": {"6": "hiuH"}},
            "7": {"series": "10-01", "graph": "塺", "previous_graph_line": 3, "previous_graph": "昫",
                  "anchor": "%塺", "reason": "commented graph", "readings": {"8": "maH"}},
        }
        original = migrate(document, manifest, ledger, [], registry)
        corrected = migrate(document, manifest, ledger, [], registry,
                            {"baseline_ref": TAG, "reading_owners": owners})
        self.assertEqual(corrected["readings"].keys(), original["readings"].keys())
        self.assertEqual(corrected["senses"], original["senses"])
        self.assertEqual(replay(corrected), document)
        graphs = corrected["occurrences"]
        self.assertEqual([graphs[r["occurrence"]]["graph_tokens"] for r in corrected["readings"].values()],
                         [["昫"], ["煦"], ["塺"]])
        self.assertEqual(audit(corrected)["corpus"]["nonprinting_occurrences"], {"comment_anchored": 1})

    def test_reviewed_fanqie_needs_exact_evidence_but_preserves_original_wording(self):
        prose = "The food vessel sense occurs at 古暮切."
        body = (r"\gsctarget{01-01}" "\n" r"\paragraph{\textoversetlarge{01-01}{\huge{古}}}" "\n"
                r"\textit{kuH} ‘food vessel’;" "\n" r"\par " + prose + "\n")
        document = "\\begin{document}\n\\markright{Schuessler Series}\n" + body + "\\end{document}\n"
        manifest = {"entries": [{"gsc_id": "01-01", "kind": "integrated_entry", "rendered_latex": body}]}
        ledger = {"01-01": {"active_document_plan": "yes", "series_reconciliation": "complete", "notes": ""}}
        candidate = {"character": "古", "mc_resolution": {"status": "independently-verified",
                     "authoritative_source": "廣韻, 古暮切", "display_forms": ["kuH"]}}
        records = [{"id": "01-01", "curated_entry": {"published_series_commentary": {"text": prose},
                                                  "proposed_additions": [candidate]}}]
        dispositions = {"baseline_ref": TAG, "commentary_clauses": {"01-01": [{
            "original": "occurs at 古暮切", "fanqie": "古暮切", "transcription": "kuH",
        }]}}
        registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_text())
        model = migrate(document, manifest, ledger, records, registry, dispositions)
        self.assertEqual(replay(model), document)
        self.assertIn(r"occurs at \dictfanqie{kuH}{古暮切}", render_semantic(model, registry))
        self.assertEqual(fanqie_review(model)["counts"], {"reviewed_interpretation": 1})
        candidate["mc_resolution"]["authoritative_source"] = "廣韻, 古暮切 and 公戶切"
        unverified = migrate(document, manifest, ledger, records, registry)
        self.assertFalse(unverified["attestations"])
        self.assertEqual(unverified["prior_reading_verifications"][0]["disposition"], "no_single_explicit_cut_locator")
        candidate["mc_resolution"]["status"] = "unreviewed"
        with self.assertRaisesRegex(ValueError, "needs exact local evidence"):
            migrate(document, manifest, ledger, records, registry, dispositions)
        candidate["reading_glosses"] = [{
            "status": "approved", "reading": "kuH", "english": "food vessel", "fanqie": "古暮切",
            "source": {"work": "廣韻", "location": "古暮切"},
        }]
        candidate_model = migrate(document, manifest, ledger, records, registry)
        candidates = fanqie_review(candidate_model)
        self.assertEqual(candidates["inherited_screening_counts"], {"one_local_inherited_interpretation": 1})
        row, = candidates["items"]
        self.assertEqual(row["disposition"], "needs_interpretation")
        self.assertFalse(row["local_candidates"])
        clause = dispositions["commentary_clauses"]["01-01"][0]
        clause.update(work="guangyun", graph="古")
        inherited = migrate(document, manifest, ledger, records, registry, dispositions)
        self.assertIn(r"occurs at \dictfanqie{kuH}{古暮切}", render_semantic(inherited, registry))
        self.assertEqual(fanqie_review(inherited)["counts"], {"reviewed_inherited_interpretation": 1})
        attestation, = inherited["attestations"].values()
        self.assertEqual(attestation["verification"], "specified_unverified")
        clause["work"] = "jiyun"
        with self.assertRaisesRegex(ValueError, "needs matching inherited local evidence"):
            migrate(document, manifest, ledger, records, registry, dispositions)
        clause["work"] = "guangyun"
        candidate["reading_glosses"][0]["source"] = {"work": "廣韻", "url": "https://example.org/transcription"}
        cited_only = migrate(document, manifest, ledger, records, registry, dispositions)
        source, = cited_only["attestations"].values()
        self.assertEqual(source["verification"], "unspecified")
        self.assertIsNone(source["locator"])
        self.assertEqual(fanqie_review(cited_only)["counts"], {"reviewed_inherited_interpretation": 1})

        clause.clear()
        clause.update(original="occurs at 古暮切", fanqie="古暮切", unpaired_reason="The cited spelling differs.")
        unpaired = migrate(document, manifest, ledger, records, registry, dispositions)
        review = fanqie_review(unpaired)
        self.assertEqual(review["counts"], {"reviewed_unpaired": 1})
        self.assertFalse(review["inherited_screening_counts"])
        self.assertEqual(review["items"][0]["unpaired_reason"], clause["unpaired_reason"])
        self.assertEqual(render_semantic(unpaired, registry),
                         render_semantic(candidate_model, registry).replace("occurs at 古暮切",
                                                                          r"occurs at \dictcut{古暮切}"))
        self.assertEqual(replay(unpaired), document)
        clause["transcription"] = "kuH"
        with self.assertRaisesRegex(ValueError, "Conflicting fanqie dispositions"):
            migrate(document, manifest, ledger, records, registry, dispositions)

    def test_citation_names_the_work_but_a_multi_cut_locator_selects_no_cut(self):
        body = (r"\gsctarget{01-01}" "\n" r"\paragraph{\textoversetlarge{01-01}{\huge{古}}}" "\n"
                r"\textit{kuH} ‘food vessel’;" "\n")
        manifest = {"entries": [{"gsc_id": "01-01", "kind": "integrated_entry", "rendered_latex": body}]}
        ledger = {"01-01": {"active_document_plan": "yes", "series_reconciliation": "complete", "notes": ""}}
        citations = ["宋本廣韻, 古暮切.", "四庫全書本集韻，公戶切 and 古暮切.",
                     "Unidentified compilation, quoting 廣韻, 古暮切."]
        records = [{"id": "01-01", "curated_entry": {"proposed_additions": [{
            "character": "古", "reading_glosses": [
                {"status": "approved", "reading": "kuH", "english": "food vessel",
                 "sources": [{"citation": citation} for citation in citations]},
            ],
        }]}}]
        registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_text())
        model = migrate(body, manifest, ledger, records, registry)
        self.assertEqual([(a["work"], a["edition"], a["transmitted_fanqie"], a["verification"])
                          for a in model["attestations"].values()],
                         [("guangyun", None, "古暮切", "specified_unverified"),
                          ("jiyun", None, None, "specified_unverified"),
                          (None, None, "古暮切", "unspecified")])
        aid = next(aid for aid, row in model["attestations"].items() if row["work"] == "jiyun")
        binding = {"fanqie": "古暮切", "reason": "The cited gloss is under the second cut."}
        dispositions = {"baseline_ref": TAG, "inherited_cut_bindings": {aid: binding}}
        reviewed = migrate(body, manifest, ledger, records, registry, dispositions)["attestations"][aid]
        self.assertEqual((reviewed["transmitted_fanqie"], reviewed["verification"]),
                         ("古暮切", "specified_unverified"))
        self.assertEqual(reviewed["locator"], citations[1])
        binding["fanqie"] = "九魚切"
        with self.assertRaisesRegex(ValueError, "unsupported inherited cut binding"):
            migrate(body, manifest, ledger, records, registry, dispositions)

    def test_suffixless_cut_screen_separates_labels_local_matches_and_explicit_cuts(self):
        model = {
            "attestations": {"a1": {"reading": "r1", "transmitted_fanqie": "沙瓦切"}},
            "readings": {"r1": {"occurrence": "g1"}},
            "occurrences": {"g1": {"series": "34-23"}},
            "notes": {
                "n1": {"target": "34-23", "kind": "published_series_commentary",
                       "text": "The county name has 沙瓦 and the cut 蘇果. Compare 沙瓦切 and 上黨."
                               "\nThe text has it under rising 沙瓦."
                               "\nExact 沙瓦 is a local spelling. The 沙瓦 entry differs. In another note: 沙瓦."
                               "\nThe cut 𡕢感 is cited. % Not the cut 祖峻"},
                "n2": {"target": "01-01", "kind": "published_series_note", "text": "It also mentions 沙瓦."},
            },
        }
        screen = suffixless_fanqie_screen(model)
        self.assertEqual([(r["spelling"], r["basis"], r["local_candidates"]) for r in screen["items"]],
                         [("沙瓦", "same_series_cut_spelling", ["a1"]),
                          ("蘇果", "labelled_context", []), ("沙瓦", "same_series_cut_spelling", ["a1"]),
                          *[("沙瓦", "same_series_cut_spelling", ["a1"])] * 3,
                          ("𡕢感", "labelled_context", [])])
        self.assertEqual(screen["open_same_spelling_counts"], {"citation_cue": 1, "no_citation_cue": 4})
        self.assertEqual([r["uncued_context_hint"] for r in screen["items"]],
                         ["relation_or_coordination", None, None, "reading_or_witness_description",
                          "following_head_or_group_noun", "other", None])
        self.assertTrue(all(r["disposition"] == "candidate" for r in screen["items"]))

    def test_bare_and_annotated_cuts_can_be_retained_without_inventing_a_pairing(self):
        text = "The cut 沙瓦.\nThe witness has 式任〈荏〉切. % omit 方〈芳〉廢切"
        decisions = [
            {"original": "cut 沙瓦", "fanqie": "沙瓦", "unpaired_reason": "Different witness."},
            {"original": "has 式任〈荏〉切", "fanqie": "式任〈荏〉切", "unpaired_reason": "Annotated witness."},
        ]
        note = {"target": "38-24", "kind": "published_series_note", "text": text,
                "clauses": commentary_clauses("n", text, decisions)}
        model = {"notes": {"n": note}, "attestations": {}}
        screen = suffixless_fanqie_screen(model)
        self.assertEqual([(r["spelling"], r["basis"], r["disposition"]) for r in screen["items"]],
                         [("沙瓦", "labelled_context", "reviewed_unpaired"),
                         ("式任〈荏〉切", "interposed_annotation", "reviewed_unpaired")])
        self.assertFalse(fanqie_review(model)["items"])
        del decisions[1]["unpaired_reason"]
        decisions[1]["transcription"] = "śimX"
        with self.assertRaisesRegex(ValueError, "Invalid reviewed fanqie clause"):
            commentary_clauses("n", text, decisions)

    def test_bare_pairing_does_not_exchange_spellers_or_infer_a_work(self):
        decision = {"original": "the cut 沙瓦", "fanqie": "沙瓦", "evidence_fanqie": "沙瓦切",
                    "transcription": "ṣwaeX", "work": "guangyun", "graph": "葰"}
        note = {"target": "34-23", "kind": "published_series_note", "text": "Under the cut 沙瓦."}
        note["clauses"] = commentary_clauses("n", note["text"], [decision])
        item, = suffixless_fanqie_screen({"notes": {"n": note}, "attestations": {}})["items"]
        self.assertEqual((item["spelling"], item["disposition"]), ("沙瓦", "reviewed_inherited_interpretation"))
        with self.assertRaisesRegex(ValueError, "preserve both transmitted spellers"):
            commentary_clauses("n", note["text"], [{**decision, "evidence_fanqie": "蘇瓦切"}])
        del decision["work"]
        with self.assertRaisesRegex(ValueError, "preserve both transmitted spellers"):
            commentary_clauses("n", note["text"], [decision])

    def test_tone_label_in_a_cut_context_is_not_a_reviewed_cut(self):
        note = {"target": "28-05", "kind": "published_series_note", "text": "A distinct 去聲 cut."}
        note["clauses"] = commentary_clauses("n", note["text"], [
            {"original": "去聲 cut", "public": "departing-tone cut", "non_fanqie": "去聲"},
        ])
        item, = suffixless_fanqie_screen({"notes": {"n": note}, "attestations": {}})["items"]
        self.assertEqual((item["spelling"], item["disposition"]), ("去聲", "reviewed_not_fanqie"))

    def test_wording_queue_excludes_reviewed_clauses_and_comment_text(self):
        text = "Keep the received reading. Do not equate the graphs. % Retain this private remark.\n\\par Preserve both cuts."
        public = {"target": "01-01", "kind": "published_series_commentary", "text": text,
                  "clauses": commentary_clauses("n", text, [
                      {"original": "Keep the received reading.", "public": "This is the received reading."},
                  ])}
        result = commentary_wording_screen({"notes": {"n": public}})
        self.assertEqual([(r["cue"], r["line_in_note"], r["column"]) for r in result["items"]],
                         [("Do not", 1, 28), ("Preserve", 2, 6)])

    def test_phonological_screen_retains_polyphony_and_does_not_normalize_cut_graphs(self):
        shengfu = [{"source_row_number": "1", "normalized_character": "古", "normalized_fanqie": "公戶",
                    "normalized_source": "廣韻"}]
        mand2mc = [{"source_row_number": str(i), "normalized_character": graph, "normalized_mc_nwh": form,
                    "normalized_guangyun": "001.01"}
                   for i, (graph, form) in enumerate([("古", "kuX"), ("古", "kuH"), ("故", "ku")], 1)]
        result = screen_fanqie_sources({"公戶切", "公户切"}, shengfu, mand2mc)
        self.assertEqual(result["pairs_with_multiple_recorded_forms"], 1)
        self.assertEqual(list(result["exact_spelling_candidates"]), ["公戶"])
        self.assertEqual(result["exact_spelling_candidates"]["公戶"]["forms"], ["kuH", "kuX"])

    def test_comparative_equations_do_not_create_lexical_readings_or_unattached_notes(self):
        body = r"""\gsctarget{13-26}
\paragraph{\textoversetlarge{13-26}{\huge{周}}}
\textit{ciuw};
\begin{itemize}
    \item 闌 lan < *[r]an = ran
    \begin{itemize}
        \item 讕 lan, lanX < *g.ra:n\footnote{A proposed reconstruction.} = ran
    \end{itemize}
\end{itemize}
"""
        manifest = {"entries": [{"gsc_id": "13-26", "kind": "integrated_entry", "rendered_latex": body}]}
        ledger = {"13-26": {"active_document_plan": "yes", "series_reconciliation": "complete", "notes": ""}}
        registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_text())
        dispositions = {"baseline_ref": TAG, "comparison_diagnostics": [{
            "series": "13-26", "lines": [5, 7], "role": "comparison_equation", "reason": "Comparison.",
        }]}
        model = migrate(body, manifest, ledger, [], registry, dispositions)
        self.assertEqual(replay(model), body)
        self.assertEqual(len(model["readings"]), 1)
        parent, child = model["comparisons"]
        self.assertEqual(model["comparisons"][child]["parent"], parent)
        self.assertEqual(model["comparisons"][child]["readings"], ["lan", "lanX"])
        note, = model["notes"].values()
        self.assertEqual((note["scope"], note["target"]), ("comparison", child))
        self.assertFalse(model["exceptions"])
        model["layout"].insert(0, {"literal": "\\begin{document}\n"})
        semantic = render_semantic(model, registry)
        matching = r"\dictcomparison{讕}{\dictreading{lan}, \dictreading{lanX}} < *g.ra:n"
        self.assertIn(matching, semantic)
        counts = verify_semantic_surfaces(model, registry, semantic)
        self.assertEqual((counts["comparison"], counts["reading"]), (2, 1))
        with self.assertRaisesRegex(ValueError, r"differs from the inventory \(comparison\)"):
            verify_semantic_surfaces(model, registry, semantic.replace(matching, matching.replace("lanX", "lanH")))

    def test_semantic_review_uses_structured_graph_reading_and_apparatus(self):
        body = r"""\gsctarget{01-01}
\paragraph{\textoversetlarge{01-01}{\huge{古}}}
{\large{ka}},\footnote{~A qualification on the phonetic value.}
\textit{kuX} ‘of old’;
故\footnote{An inherited note.}
\textit{kuH} ‘cause’;
\par \textit{Guangyun}: 古暮切 (\textit{kuH}); see \gsclink{01-01}.
"""
        document = (
            "\\begin{document}\n\\markright{Schuessler Series}\n\\pilotentry{%\n"
            + body + "}\n\\end{document}\n"
        )
        manifest = {"entries": [{"gsc_id": "01-01", "kind": "integrated_entry", "rendered_latex": body}]}
        ledger = {"01-01": {"active_document_plan": "yes", "series_reconciliation": "complete", "notes": ""}}
        registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_text())
        commentary = r"\textit{Guangyun}: 古暮切 (\textit{kuH}); see \gsclink{01-01}."
        records = [{"id": "01-01", "curated_entry": {
            "published_series_commentary": {"text": commentary},
            "published_series_note": {"text": "A qualification on the phonetic value."},
        }}]
        model = migrate(document, manifest, ledger, records, registry)
        self.assertEqual(replay(model), document)
        note, = [n for n in model["notes"].values() if n["kind"] == "printed_character_footnote"]
        self.assertEqual(model["occurrences"][note["target"]]["graph_tokens"], ["故"])
        rendered = render_semantic(model, registry)
        self.assertIn(r"\dictgraph{故}\dictcharfootnote{b}{An inherited note.}", rendered)
        self.assertIn(r"\dicttranslit{ka}", rendered)
        self.assertIn(r"\dictreading{kuX}\space\dictgloss{of old};", rendered)
        self.assertIn(r"\dictwork{Guǎngyùn}: \dictfanqie{kuH}{古暮切}; see \dictxref{01-01}", rendered)
        surfaces = verify_semantic_surfaces(model, registry, rendered)
        self.assertEqual((surfaces["reading"], surfaces["gloss"], surfaces["charfootnote"]), (2, 2, 2))
        with self.assertRaisesRegex(ValueError, "differs from the inventory"):
            verify_semantic_surfaces(model, registry,
                                     rendered.replace(r"\dictreading{kuX}", r"\dictreading{kuH}", 1))
        paired, = fanqie_review(model)["items"]
        self.assertEqual(paired["explicit_interpretation"], "kuH")
        self.assertEqual(paired["disposition"], "already_paired")
        self.assertNotIn(r"\dictreading{kuH}\dictattestation", rendered)
        self.assertIn(r"\newcommand{\dictattestation}[1]{\raisebox{-0.3ex}{\normalfont\dictsize{8}{10}", rendered)
        self.assertIn(r"\dicthead{\dictgraph{\huge{古}}}", rendered)
        self.assertIn(r"\dictcommentary{\dictwork{Guǎngyùn}", rendered)
        unglossed = body.replace(" ‘cause’", "")
        unglossed_document = document.replace(body, unglossed)
        updated = migrate(unglossed_document,
                          {"entries": [{**manifest["entries"][0], "rendered_latex": unglossed}]},
                          ledger, records, registry)
        reading_node, = [n for n in updated["layout"] if n.get("reading")
                         and updated["readings"][n["reading"]]["transcription"] == "kuH"]
        reading_node["sense"] = "new-sense"
        updated["senses"]["new-sense"] = {"reading": reading_node["reading"], "english": "cause"}
        updated["readings"][reading_node["reading"]]["gloss_status"] = "present"
        self.assertEqual(replay(updated), unglossed_document)
        self.assertIn(r"\dictreading{kuH}\space\dictgloss{cause};", render_semantic(updated, registry))
        self.assertEqual(alphabetic_marker(27), "aa")
        node, = [node for node in model["layout"] if "series_note" in node]
        model["notes"][node["series_note"]]["text"] = "Source comparison revised."
        self.assertIn(r"\par \dictcommentary{Source comparison revised.}", render_semantic(model, registry))
        self.assertIn(r"\par Source comparison revised.", replay(model))
        model["notes"][node["series_note"]]["text"] = (
            r"Guangyun \parencite[Guangyun]{Guangyun} quotes ‘Jiyun’."
        )
        self.assertIn(r"\dictwork{Guǎngyùn} \parencite[Guangyun]{Guangyun} quotes ‘Jiyun’.",
                      render_semantic(model, registry))
        model["notes"][node["series_note"]]["text"] = r"Compare 𡕢感反 (\textit{kamX})."
        self.assertIn(r"\dictfanqie{kamX}{𡕢感反}", render_semantic(model, registry))
        self.assertEqual(fanqie_review(model)["items"][0]["transmitted"], "𡕢感反")
        wrapper, = [n for n in model["notes"].values() if n["kind"] == "printed_series_footnote"]
        self.assertNotIn("text", wrapper)
        model["notes"][wrapper["body_note"]]["text"] = "Revised phonetic qualification."
        self.assertIn(r"\dictcharfootnote{a}{~Revised phonetic qualification.}", render_semantic(model, registry))

        dispositions = {
            "baseline_ref": TAG,
            "commentary_clauses": {"01-01": [{
                "original": r"see \gsclink{01-01}.",
                "public": r"compare \gsclink{01-01}.",
                "scholarly_reason": "The witness offers a comparison, not an identification.",
            }]},
        }
        model = migrate(document, manifest, ledger, records, registry, dispositions)
        self.assertEqual(replay(model), document)
        rendered = render_semantic(model, registry)
        self.assertIn(r"compare \dictxref{01-01}.", rendered)
        self.assertNotIn("not an identification", rendered)
        counts = audit(model)["corpus"]["reviewed_commentary_clauses"]
        self.assertEqual(counts["reviewed_scholarly_clarification"], 1)
        dispositions["commentary_clauses"]["01-01"][0]["scholarly_reason"] = ""
        with self.assertRaisesRegex(ValueError, "Scholarly clarification needs"):
            migrate(document, manifest, ledger, records, registry, dispositions)
