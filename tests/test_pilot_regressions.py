from __future__ import annotations

import json
import re
import sys
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import evaluate_pilot_render  # noqa: E402
import analyze_hierarchy_gap  # noqa: E402
import build_semantic_evidence  # noqa: E402
import render_curated_series  # noqa: E402


class PilotRegressionTests(unittest.TestCase):
    def load_active_entries(self) -> list[dict[str, object]]:
        active_ids = set(render_curated_series.DEFAULT_IDS)
        entries = evaluate_pilot_render.load_curated_entries(ROOT / "data/entries/curation")
        return [entry for entry in entries if entry["id"] in active_ids]

    def extract_entry_block(self, rendered: str, entry_id: str) -> str:
        block = evaluate_pilot_render.extract_entry_block(rendered, entry_id)
        assert block is not None
        return block

    def test_current_pilot_readiness_is_ready(self) -> None:
        entries = self.load_active_entries()
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        metrics = evaluate_pilot_render.evaluate_entries(entries, rendered)
        self.assertEqual(metrics["overall_status"], "ready")

    def test_current_curated_entries_have_full_semantic_and_transliteration_coverage(self) -> None:
        entries = self.load_active_entries()
        proposed = [
            (e["id"], c)
            for e in entries
            for c in e.get("proposed_additions", [])
        ]
        self.assertTrue(proposed)
        missing_semantic = [
            f"{entry_id}:{candidate.get('character')}"
            for entry_id, candidate in proposed
            if not candidate.get("semantic_assignment")
        ]
        self.assertFalse(
            missing_semantic,
            msg=f"Missing semantic_assignment for: {', '.join(missing_semantic)}",
        )
        missing_transliteration = [
            f"{entry_id}:{candidate.get('character')}"
            for entry_id, candidate in proposed
            if not candidate.get("transliteration_latex")
        ]
        self.assertFalse(
            missing_transliteration,
            msg=(
                "Missing transliteration_latex for: "
                + ", ".join(missing_transliteration)
            ),
        )
        missing_render = [
            f"{entry_id}:{candidate.get('character')}"
            for entry_id, candidate in proposed
            if not candidate.get("render_latex")
        ]
        self.assertFalse(
            missing_render,
            msg=f"Missing render_latex for: {', '.join(missing_render)}",
        )
        missing_mc = [
            f"{entry_id}:{candidate.get('character')}"
            for entry_id, candidate in proposed
            if not candidate.get("mc_resolution")
        ]
        self.assertFalse(
            missing_mc,
            msg=f"Missing mc_resolution for: {', '.join(missing_mc)}",
        )

    def test_26_28_missing_head_packet_is_fully_resolved(self) -> None:
        entry = json.loads((ROOT / "data/entries/curation/26-28.json").read_text(encoding="utf-8"))
        resolved = entry.get("resolved_series_root") or {}
        self.assertEqual(resolved.get("character"), "𠂔")
        self.assertEqual(resolved.get("root"), "sy")
        self.assertTrue(all(candidate.get("transliteration_latex") for candidate in entry["proposed_additions"]))
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        self.assertIn(r"\paragraph{\textoversetlarge{26-28}{\huge{𠂔}}}", rendered)

    def test_08_03_and_08_22_researched_packets_are_fully_resolved(self) -> None:
        for entry_id, expected_abbreviation in (("08-03", "mag"), ("08-22", "bamb")):
            entry = json.loads((ROOT / "data/entries/curation" / f"{entry_id}.json").read_text(encoding="utf-8"))
            candidate = entry["proposed_additions"][0]
            assignment = candidate.get("semantic_assignment") or {}
            self.assertEqual(assignment.get("abbreviation"), expected_abbreviation)
            self.assertTrue(candidate.get("transliteration_latex"))
            self.assertTrue(candidate.get("render_latex"))

        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        self.assertIn(r"\paragraph{\textoversetlarge{08-03}{\huge{覡}}}", rendered)
        self.assertIn(r"\paragraph{\textoversetlarge{08-22}{\huge{簚}}}", rendered)

    def test_four_special_cases_render_with_abstract_labels_and_footnotes(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        self.assertRegex(rendered, re.compile(r"\{\\large\{py[₀₁₂₃₄₅₆₇₈₉]*\\textsuperscript\{˸discr\}\}\},"))
        self.assertRegex(rendered, re.compile(r"\{\\large\{\\textsuperscript\{discr˸\}paṅ[₀₁₂₃₄₅₆₇₈₉]*\}\},"))
        self.assertRegex(rendered, re.compile(r"\{\\large\{\\textsuperscript\{prior·\}(?:q|r)am(?:[₀₁₂₃₄₅₆₇₈₉]+)?\}\},"))
        self.assertRegex(rendered, re.compile(r"\{\\large\{\\textsuperscript\{prior·\}kyr[₀₁₂₃₄₅₆₇₈₉]*\}\},"))

    def test_stroke_component_cases_follow_historical_overrides(self) -> None:
        expected_none = (
            ("03-06", "羌"),
            ("12-10", "甬"),
            ("16-22", "少"),
            ("16-33", "少"),
            ("09-22", "丼"),
            ("04-61", "㕻"),
        )
        for entry_id, character in expected_none:
            entry = json.loads((ROOT / "data/entries/curation" / f"{entry_id}.json").read_text(encoding="utf-8"))
            candidate = next(item for item in entry["proposed_additions"] if item["character"] == character)
            assignment = candidate.get("semantic_assignment") or {}
            self.assertEqual(assignment.get("position"), "none")
            self.assertIsNone(assignment.get("abbreviation"))
            self.assertNotIn(r"\textsuperscript", candidate.get("transliteration_latex") or "")

        for entry_id, character, position in (("21-12", "太", "suffix-colon"), ("11-09", "玉", "suffix-dot")):
            entry = json.loads((ROOT / "data/entries/curation" / f"{entry_id}.json").read_text(encoding="utf-8"))
            candidate = next(item for item in entry["proposed_additions"] if item["character"] == character)
            assignment = candidate.get("semantic_assignment") or {}
            self.assertEqual(assignment.get("abbreviation"), "discr")
            self.assertEqual(assignment.get("position"), position)
            self.assertIn("discr", candidate.get("transliteration_latex") or "")

        resolved = json.loads((ROOT / "data/entries/curation/04-52.json").read_text(encoding="utf-8"))
        resolved_candidate = next(item for item in resolved["proposed_additions"] if item["character"] == "𣬔")
        resolved_assignment = resolved_candidate.get("semantic_assignment") or {}
        self.assertEqual(resolved_assignment.get("abbreviation"), "lepus")
        self.assertEqual(resolved_assignment.get("position"), "prefix-colon")
        self.assertEqual(resolved_assignment.get("semantic_component"), "兔")

    def test_generated_override_footnotes_anchor_to_first_transliteration_line(self) -> None:
        active_entries = self.load_active_entries()
        seen: list[str] = []
        for entry in active_entries:
            for candidate in entry.get("proposed_additions", []):
                character = candidate["character"]
                if character not in build_semantic_evidence.CHARACTER_FOOTNOTE_OVERRIDES:
                    continue
                seen.append(character)
                render_latex = candidate.get("render_latex") or ""
                lines = [line for line in render_latex.splitlines() if line.strip()]
                self.assertGreaterEqual(len(lines), 2, msg=f"{character} render block is unexpectedly short")
                self.assertNotIn(r"\footnote{", lines[0], msg=f"{character} footnote is still attached to the character line")
                self.assertIn(r"\footnote{", lines[1], msg=f"{character} footnote is not attached to the first transliteration line")
                if character == "𣬔":
                    self.assertIn("phonetic element", render_latex)
                    self.assertNotIn("phonetic line", render_latex)
        self.assertEqual(sorted(seen), sorted(build_semantic_evidence.CHARACTER_FOOTNOTE_OVERRIDES))

    def test_generated_sample_retains_semantic_superscripts_without_visible_mc_warning(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        self.assertNotIn(r"{\footnotesize[MC disagreement among imported sources]}", rendered)
        self.assertIn(r"{\large{\textsuperscript{oryz·}ka}},", rendered)
        self.assertIn(r"{\large{kym}},", rendered)
        self.assertRegex(
            rendered,
            re.compile(r"\{\\large\{\\textsuperscript\{lepus˸\}ry[₀₁₂₃₄₅₆₇₈₉]*\}\},"),
        )
        block_0452 = self.extract_entry_block(rendered, "04-52")
        self.assertIn("phonetic element", block_0452)
        self.assertNotIn("phonetic line", block_0452)
        self.assertNotIn(r"\textsuperscript{𭯍˸}", rendered)
        self.assertNotIn("ŋrrar", rendered)
        self.assertRegex(
            rendered,
            re.compile(r"\{\\large\{\\textsuperscript\{bamb˸\}[^}]*\\textoverset\{a\}\{a\}k[₀₁₂₃₄₅₆₇₈₉]*\}\},"),
        )
        self.assertRegex(
            rendered,
            re.compile(r"\{\\large\{\\textsuperscript\{herb˸\}[^}]*\\textoverset\{a\}\{a\}k[₀₁₂₃₄₅₆₇₈₉]*\}\},"),
        )
        entries = self.load_active_entries()
        expected_multicol_blocks = 1 + len(render_curated_series.group_entries_by_rhyme_section(entries))
        self.assertEqual(rendered.count(r"\begin{multicols*}{2}"), expected_multicol_blocks)
        self.assertEqual(rendered.count(r"\raggedcolumns"), expected_multicol_blocks)
        self.assertEqual(rendered.count(r"\pilotentry{%"), len(render_curated_series.DEFAULT_IDS))

    def test_21_10_public_transliteration_surface_uses_project_notation(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        block = self.extract_entry_block(rendered, "21-10")

        self.assertRegex(
            block,
            re.compile(r"\\paragraph\{\\textoversetlarge\{21-10\}\{\\huge\{乂\}\}\}\n\{\\large\{ṅat[₀₁₂₃₄₅₆₇₈₉]*\}\},"),
        )
        self.assertNotIn(r"{\large{ŋat", block)
        self.assertRegex(
            block,
            re.compile(r"刈\t%yi4\n\{\\large\{ṅat\\textsuperscript\{·cult\}\}\},"),
        )
        self.assertNotRegex(block, re.compile(r"刈\t%yi4\n\{\\large\{ṅat\}\},"),)
        self.assertRegex(
            block,
            re.compile(r"艾\t%ai4 / yi4 / ài\n\{\\large\{\\textsuperscript\{herb˸\}ṅat\}\},"),
        )

    def test_28_01_includes_editorial_note_for_bs_preinitial_analysis(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        block = self.extract_entry_block(rendered, "28-01")

        self.assertIn("public root remains ʔuy", block)
        self.assertIn("*k-ʔujʔ", block)

    def test_generated_sample_orders_entries_by_schuessler_id(self) -> None:
        entries = self.load_active_entries()
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        # Collect IDs from both primary headings (\textoversetlarge) and compact secondary headings
        # (\paragraph{\textbf{ID.}}), preserving document order via match positions.
        positions: list[tuple[int, str]] = []
        for m in re.finditer(r"\\paragraph\{\\textoversetlarge\{([^}]+)\}", rendered):
            positions.append((m.start(), m.group(1)))
        for m in re.finditer(r"\\paragraph\{\\textbf\{([^.}]+)\.\}\}", rendered):
            positions.append((m.start(), m.group(1)))
        actual_ids = [id_ for _, id_ in sorted(positions)]
        expected_ids = [entry["id"] for entry in render_curated_series.sort_entries(entries)]
        self.assertEqual(actual_ids, expected_ids)

    def test_baxter_sagart_groupings_render_only_approved_pairs(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        expected_primary_to_secondaries = {
            "04-26": ["04-29"],
            "05-37": ["13-74"],
            "15-07": ["27-20"],
            "30-19": ["30-20"],
            "23-12": ["25-13"],
            "13-71": ["16-36", "36-24"],
        }
        self.assertEqual(rendered.count(r"\baxtersagartnote{"), 6)
        self.assertNotIn(r"\textit{Baxter--Sagart grouping.}", rendered)
        for primary_id, secondary_ids in expected_primary_to_secondaries.items():
            primary_block = self.extract_entry_block(rendered, primary_id)
            note_index = primary_block.find(r"\baxtersagartnote{")
            self.assertNotEqual(note_index, -1, msg=f"{primary_id} missing grouping note")
            secondary_material_index = primary_block.find(r"\item \textbf{Schuessler")
            if secondary_material_index != -1:
                self.assertLess(secondary_material_index, note_index)
            # Note uses \gsclink{ID} so bare "treated together under {primary_id}" won't appear.
            # Instead check the note contains \gsclink{primary_id} and "treated together under".
            self.assertIn("treated together under", primary_block)
            self.assertIn(rf"\gsclink{{{primary_id}}}", primary_block)
            for secondary_id in secondary_ids:
                self.assertIn(rf"\gsclink{{{secondary_id}}}", primary_block)

    def test_06_21_uses_unabbreviated_head_graph_in_rendered_block(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        entry = json.loads((ROOT / "data/entries/curation/06-21.json").read_text(encoding="utf-8"))
        resolved = entry.get("resolved_series_root") or {}
        block = self.extract_entry_block(rendered, "06-21")
        self.assertIn(r"\huge{仌}", block)
        self.assertNotIn(r"\huge{冫}", block)
        self.assertNotIn("冫 *pyṅ", block)
        self.assertNotIn(r"{\large{*pyṅ}}", block)
        self.assertNotIn("  *pyṅ", block)
        self.assertNotIn("*pyṅ", block)
        self.assertIn("pyṅ", block)
        self.assertEqual(resolved.get("source_head_graph"), "冫")
        self.assertEqual(resolved.get("display_head_graph"), "仌")
        self.assertTrue(any(row.get("character") == "冫" for row in entry["proposed_additions"][0].get("bs_gsr_rows", [])))
        self.assertTrue(any(row.get("character") == "冫" for row in entry["proposed_additions"][0].get("mand2mc_rows", [])))

    def test_secondary_entries_render_as_cross_references_not_full_duplicates(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        overrides = json.loads((ROOT / "data/baxter_sagart/rendering_overrides.json").read_text(encoding="utf-8"))
        verification_by_id = {
            gsc_id: record
            for merge in (overrides.get("merges") or [])
            for gsc_id, record in (merge.get("source_head_verification") or {}).items()
            if isinstance(record, dict)
        }
        secondary_to_primary = {
            "04-29": "04-26",
            "13-74": "05-37",
            "27-20": "15-07",
            "30-20": "30-19",
            "25-13": "23-12",
            "16-36": "13-71",
            "36-24": "13-71",
        }
        for secondary_id, primary_id in secondary_to_primary.items():
            verification = verification_by_id.get(secondary_id) or {}
            head_graph = str(verification.get("schuessler_source_head_graph") or "").strip()
            self.assertTrue(
                verification.get("schuessler_source_head_verified"),
                msg=f"{secondary_id}: missing verified source head graph for B&S note",
            )
            self.assertTrue(head_graph, msg=f"{secondary_id}: missing source head graph in verification data")
            secondary_block = self.extract_entry_block(rendered, secondary_id)
            # Secondary entries must use compact paragraph heading, NOT \textoversetlarge.
            self.assertIn(rf"\paragraph{{\textbf{{{secondary_id}.}}}}", secondary_block)
            self.assertNotIn(r"\textoversetlarge", secondary_block)
            self.assertIn("Retained as a Schuessler cross-reference", secondary_block)
            # Notes use \gsclink{primary_id} rather than bare "see primary_id".
            self.assertIn(rf"\gsclink{{{primary_id}}}", secondary_block)
            self.assertIn(head_graph, secondary_block)
            self.assertNotIn(r"\huge{", secondary_block)
            self.assertNotRegex(secondary_block, re.compile(r"^\{\\large\{", re.M))
            self.assertNotIn(r"\begin{itemize}[noitemsep]", secondary_block)
            self.assertNotIn("within K.", secondary_block)

    def test_secondary_roots_and_subscripts_are_preserved_in_source_data(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        expectations = {
            "04-29": "ty₈",
            "13-74": "muk₂",
            "27-20": "luṅ₄",
            "30-20": "mut₆",
            "25-13": "qon₃",
            "16-36": "sam₂",
            "36-24": "sam₃",
        }
        for secondary_id, expected_display_root in expectations.items():
            source_entry = json.loads((ROOT / "data/entries/curation" / f"{secondary_id}.json").read_text(encoding="utf-8"))
            self.assertEqual(
                (source_entry.get("resolved_series_root") or {}).get("display_root"),
                expected_display_root,
            )
            secondary_block = self.extract_entry_block(rendered, secondary_id)
            self.assertNotIn(expected_display_root, secondary_block)

    def test_grouping_note_language_avoids_disallowed_public_terms(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        note_text_chunks: list[str] = []
        for entry_id in [
            "04-26",
            "04-29",
            "05-37",
            "13-74",
            "15-07",
            "27-20",
            "30-19",
            "30-20",
            "23-12",
            "25-13",
            "13-71",
            "16-36",
            "36-24",
        ]:
            block = self.extract_entry_block(rendered, entry_id)
            for line in block.splitlines():
                if any(
                    marker in line
                    for marker in [
                        "Baxter--Sagart grouping",
                        "Schuessler distinguishes",
                        "treated together under",
                        "see ",
                        "cross-reference",
                        "headed ",
                    ]
                ):
                    note_text_chunks.append(line)
        note_text = " ".join(note_text_chunks).lower()
        self.assertNotIn("this material here", note_text)
        self.assertNotIn("this material", note_text)
        self.assertNotIn("this book", note_text)
        self.assertNotIn("pilot", note_text)
        self.assertNotIn("confirmed", note_text)
        self.assertNotIn("proven", note_text)
        self.assertNotIn("the present entry", note_text)

    def test_grouping_notes_contain_compact_source_locators(self) -> None:
        """Notes must contain Schuessler locators. B&S 2014 locator required only where a page is located."""
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        # All entries must have a Schuessler locator.
        for entry_id in [
            "04-26", "04-29", "05-37", "13-74", "15-07", "27-20",
            "30-19", "30-20", "23-12", "25-13", "13-71", "16-36", "36-24",
        ]:
            block = self.extract_entry_block(rendered, entry_id)
            grouping_lines = [
                line for line in block.splitlines()
                if any(marker in line for marker in [
                    "Baxter--Sagart grouping", "Schuessler", "treated together under", "see ",
                ])
            ]
            grouping_text = " ".join(grouping_lines)
            self.assertIn("Sch. 2009", grouping_text,
                          msg=f"Entry {entry_id} note lacks Schuessler locator")
        # Cases where a B&S 2014 page number HAS been located must include it.
        bs_page_cases = {
            "23-12": r"B\&S 2014: 34",
            "25-13": r"B\&S 2014: 34",
            "13-71": r"B\&S 2014: 176",
            "16-36": r"B\&S 2014: 176",
            "36-24": r"B\&S 2014: 176",
        }
        for entry_id, expected_locator in bs_page_cases.items():
            block = self.extract_entry_block(rendered, entry_id)
            self.assertIn(expected_locator, block,
                          msg=f"Entry {entry_id} note lacks located B&S locator '{expected_locator}'")

    def test_30_19_primary_does_not_duplicate_30_20_series_block(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        primary_block = self.extract_entry_block(rendered, "30-19")
        secondary_block = self.extract_entry_block(rendered, "30-20")
        self.assertIn(r"\baxtersagartnote{", primary_block)
        self.assertNotIn(r"\item \textbf{Schuessler 30-20}", primary_block)
        self.assertNotIn("mut₆", primary_block)
        # Secondary must use compact heading, NOT \textoversetlarge.
        self.assertIn(r"\paragraph{\textbf{30-20.}}", secondary_block)
        self.assertNotIn(r"\textoversetlarge", secondary_block)
        self.assertNotIn(r"\huge{勿}", secondary_block)
        self.assertNotRegex(secondary_block, re.compile(r"^\{\\large\{", re.M))

    def test_grouping_notes_do_not_infer_shared_head_graphs(self) -> None:
        """Generated grouping notes must not use renderer-inferred 'all headed X' or 'both headed X' phrases."""
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        self.assertNotIn("all headed", rendered)
        self.assertNotIn("both headed", rendered)
        # Specific head-graph phrases that must never appear in public generated notes.
        forbidden_headed_phrases = [
            "headed 止", "headed 冒", "headed 蟲", "headed 勿", "headed 奐", "headed 髟",
        ]
        for phrase in forbidden_headed_phrases:
            self.assertNotIn(phrase, rendered, msg=f"Rendered TeX contains forbidden phrase: '{phrase}'")
        self.assertNotIn("within K.", rendered)
        self.assertNotIn("implicit merge", rendered)
        # Also confirm specific historically problematic entries.
        for entry_id in ("30-19", "30-20", "04-26", "04-29", "23-12", "25-13", "13-71", "16-36", "36-24"):
            block = self.extract_entry_block(rendered, entry_id)
            self.assertNotIn("all headed", block, msg=f"{entry_id}: block contains 'all headed'")
            self.assertNotIn("both headed", block, msg=f"{entry_id}: block contains 'both headed'")

    def test_grouping_notes_contain_source_specific_wording(self) -> None:
        """Source-specific primary notes contain their expected terms; neutral notes contain K-numbers only."""
        import json as _json
        overrides_path = ROOT / "data/baxter_sagart/rendering_overrides.json"
        overrides = _json.loads(overrides_path.read_text(encoding="utf-8"))
        note_status_by_primary = {
            m["primary_gsc_id"]: m.get("public_note_status", "")
            for m in (overrides.get("merges") or [])
        }
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        # Source-specific notes must contain their specific scholarly terms.
        source_specific_claims = {
            "04-26": ["later-added phonetic", "K.961"],
            "23-12": ["graphs and rimes", "GSR 167"],
            "13-71": ["K.1154"],
            "30-19": ["oracle-bone", "K.503"],
        }
        for entry_id, expected_terms in source_specific_claims.items():
            block = self.extract_entry_block(rendered, entry_id)
            for term in expected_terms:
                self.assertIn(term, block, msg=f"{entry_id}: source-specific note lacks expected term '{term}'")
        # Neutral notes must contain the K-number locators but must not assert unverified source mechanisms.
        neutral_k_numbers = {
            "05-37": "K.1062",
            "15-07": "K.1009",
        }
        neutral_forbidden_claims = {
            "05-37": ["cross-references additional", "rhyme section"],
            "15-07": ["rhyme section", "蟲/虫"],
        }
        for entry_id, k_number in neutral_k_numbers.items():
            block = self.extract_entry_block(rendered, entry_id)
            self.assertIn(k_number, block, msg=f"{entry_id}: neutral note should still mention {k_number}")
            status = note_status_by_primary.get(entry_id, "")
            self.assertEqual(status, "neutral", msg=f"{entry_id}: expected neutral status, got '{status}'")
            for forbidden in neutral_forbidden_claims.get(entry_id, []):
                self.assertNotIn(forbidden, block,
                                 msg=f"{entry_id}: neutral note must not claim '{forbidden}' (unverified)")
        self.assertNotIn("within K.", rendered)

    def test_baxter_sagart_source_head_verification_covers_all_active_merges(self) -> None:
        overrides = json.loads((ROOT / "data/baxter_sagart/rendering_overrides.json").read_text(encoding="utf-8"))
        for merge in overrides.get("merges", []):
            primary_id = str(merge.get("primary_gsc_id") or "")
            secondary_ids = [str(item) for item in merge.get("secondary_gsc_ids") or [] if str(item)]
            verification = merge.get("source_head_verification") or {}
            for gsc_id in [primary_id, *secondary_ids]:
                record = verification.get(gsc_id)
                self.assertIsInstance(record, dict, msg=f"{gsc_id}: missing verification record")
                self.assertTrue(
                    record.get("schuessler_source_head_verified"),
                    msg=f"{gsc_id}: source head is not marked verified",
                )
                self.assertTrue(
                    record.get("schuessler_source_head_graph"),
                    msg=f"{gsc_id}: verification record lacks source head graph",
                )
                self.assertTrue(
                    record.get("source_relation_verified"),
                    msg=f"{gsc_id}: source relation is not marked verified",
                )

    def test_build_semantic_evidence_core_functions(self) -> None:
        """Regression test for build_semantic_evidence.py core functions after dedupe_preserve regression."""
        import sys as _sys
        _sys.path.insert(0, str(ROOT / "scripts"))
        import build_semantic_evidence as bse
        # dedupe_preserve must exist and work correctly.
        result = bse.dedupe_preserve(["a", "b", "a", "c", "b"])
        self.assertEqual(result, ["a", "b", "c"])
        self.assertEqual(bse.dedupe_preserve([]), [])
        # format_candidate_footnote must produce \footnote{~ prefix.
        fn = bse.format_candidate_footnote("The suffix test")
        self.assertTrue(fn.startswith(r"\footnote{~"),
                        msg=f"format_candidate_footnote output does not start with \\footnote{{~}}: {fn[:40]!r}")
        # The two functions must both be importable top-level attributes.
        self.assertTrue(callable(bse.dedupe_preserve))
        self.assertTrue(callable(bse.format_candidate_footnote))

    def test_source_relation_audit_statuses_are_valid(self) -> None:
        """All active merges must use valid audit_status values; 'audited-from-template-evidence' is not acceptable."""
        import json as _json
        overrides_path = ROOT / "data/baxter_sagart/rendering_overrides.json"
        overrides = _json.loads(overrides_path.read_text(encoding="utf-8"))
        valid_statuses = set(overrides.get("audit_status_vocabulary") or [
            "source-verified",
            "source-verified-but-bs-page-missing",
            "needs-source-audit",
            "render-only-neutral-note",
        ])
        for merge in (overrides.get("merges") or []):
            primary_id = merge.get("primary_gsc_id", "?")
            status = merge.get("audit_status", "")
            self.assertIn(
                status, valid_statuses,
                msg=f"{primary_id}: invalid audit_status '{status}'. Use one of: {valid_statuses}",
            )
            self.assertNotEqual(
                status, "audited-from-template-evidence",
                msg=f"{primary_id}: 'audited-from-template-evidence' is not a valid final audit_status",
            )

    def test_source_verified_requires_located_bs_pages(self) -> None:
        """Merges with audit_status='source-verified' must have bs_source_pages that is not 'not separately located'."""
        import json as _json
        overrides_path = ROOT / "data/baxter_sagart/rendering_overrides.json"
        overrides = _json.loads(overrides_path.read_text(encoding="utf-8"))
        for merge in (overrides.get("merges") or []):
            primary_id = merge.get("primary_gsc_id", "?")
            status = merge.get("audit_status", "")
            bs_pages = merge.get("bs_source_pages", "")
            if status == "source-verified":
                self.assertNotEqual(
                    bs_pages, "not separately located",
                    msg=f"{primary_id}: audit_status='source-verified' but bs_source_pages is unlocated",
                )

    def test_no_source_specific_unverified_public_note_status(self) -> None:
        """No active merge may have public_note_status='source-specific-unverified'."""
        import json as _json
        overrides_path = ROOT / "data/baxter_sagart/rendering_overrides.json"
        overrides = _json.loads(overrides_path.read_text(encoding="utf-8"))
        for merge in (overrides.get("merges") or []):
            primary_id = merge.get("primary_gsc_id", "?")
            note_status = merge.get("public_note_status", "")
            self.assertNotEqual(
                note_status, "source-specific-unverified",
                msg=f"{primary_id}: public_note_status='source-specific-unverified' is not allowed; "
                    "either verify the claim or change to 'neutral'",
            )

    def test_primary_grouping_notes_use_baxtersagartnote_macro(self) -> None:
        """All six primary Baxter-Sagart grouping notes must use \\baxtersagartnote{...}, not raw \\noindent."""
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        primary_ids = ("04-26", "05-37", "15-07", "30-19", "23-12", "13-71")
        for entry_id in primary_ids:
            block = self.extract_entry_block(rendered, entry_id)
            self.assertIn(r"\baxtersagartnote{", block,
                          msg=f"{entry_id}: primary grouping block does not use \\baxtersagartnote{{...}}")
            self.assertNotIn(r"\textit{Baxter--Sagart grouping.}", block,
                             msg=f"{entry_id}: primary grouping block uses deprecated raw \\noindent note form")

    def test_footnote_special_characters_have_spacing(self) -> None:
        """Candidate footnotes must begin with a thin space (~) after the marker to avoid 'aThe' collisions."""
        import sys
        sys.path.insert(0, str(ROOT / "scripts"))
        import build_semantic_evidence as bse
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        # Check each special-character footnote individually by looking for its distinctive text prefix.
        char_to_prefix = {
            "丕": r"\footnote{~The suffix",
            "旁": r"\footnote{~Here",
            "燅": r"\footnote{~Here",
            "艱": r"\footnote{~Here",
            "𣬔": r"\footnote{~Here",
        }
        for char, prefix in char_to_prefix.items():
            self.assertIn(prefix, rendered,
                          msg=f"Footnote for {char!r} does not contain expected '{prefix}' in rendered TeX")
        # Also verify format_candidate_footnote produces the expected form.
        for char, footnote_text in bse.CHARACTER_FOOTNOTE_OVERRIDES.items():
            result = bse.format_candidate_footnote(footnote_text)
            self.assertTrue(result.startswith(r"\footnote{~"),
                            msg=f"format_candidate_footnote for {char!r} does not begin with \\footnote{{~}}")

    def test_gsc_hyperlink_targets_and_links_are_generated(self) -> None:
        """Every rendered entry must have a \\gsctarget, and BS notes must use \\gsclink."""
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        # All active grouping IDs (both primary and secondary) must have targets.
        active_ids = [
            "04-26", "04-29",
            "05-37", "13-74",
            "15-07", "27-20",
            "30-19", "30-20",
            "23-12", "25-13",
            "13-71", "16-36", "36-24",
        ]
        for gsc_id in active_ids:
            self.assertIn(rf"\gsctarget{{{gsc_id}}}", rendered,
                          msg=f"\\gsctarget{{{gsc_id}}} not found in generated TeX")
            self.assertIn(rf"\gsclink{{{gsc_id}}}", rendered,
                          msg=f"\\gsclink{{{gsc_id}}} not found in generated TeX")
        # Macro definitions must be present.
        self.assertIn(r"\newcommand{\gsctarget}", rendered)
        self.assertIn(r"\newcommand{\gsclink}", rendered)
        # No BS note should have a bare unlinked secondary ID in "see" position.
        for secondary_id in ("04-29", "13-74", "27-20", "30-20", "25-13", "16-36", "36-24"):
            block = self.extract_entry_block(rendered, secondary_id)
            self.assertIn(rf"\gsclink{{", block,
                          msg=f"{secondary_id}: secondary note lacks \\gsclink")

    def test_bibliography_chinese_authors_display_correctly(self) -> None:
        """Chinese bibliography entries must not show CJK surname + roman initials in PDF bib output.

        Author fields use double braces so biblatex treats the full string as the family name.
        A shortauthor field provides the roman surname for in-text citation labels.
        """
        bib_text = (ROOT / "asia.bib").read_text(encoding="utf-8")
        expected_entries = {
            "Ji2014Shuowen": ("Ji Xusheng 季旭昇", "Ji"),
            "Ying2023ZhouPhonology": ("Ying Jinqi 應金琦", "Ying"),
            "Li1998NanyueTally": ("Li Jiahao 李家浩", "Li"),
            "Xu2022ShangchengPi": ("Xu Jungang 徐俊剛", "Xu"),
            "He2025SpecialPhonology": ("He Mingfei 何鳴飛", "He"),
        }
        for key, (full_name, short) in expected_entries.items():
            # Double-braced author field prevents CJK parsing as family name.
            double_braced = "{{" + full_name + "}}"
            self.assertIn(double_braced, bib_text,
                          msg=f"{key}: author field not double-braced ({double_braced!r} missing)")
            # shortauthor provides the roman surname for in-text citations.
            short_field = f"shortauthor = {{{short}}}"
            self.assertIn(short_field, bib_text,
                          msg=f"{key}: {short_field!r} missing from bib")

    def test_bibliography_provenance_notes_are_not_visible(self) -> None:
        """Provenance notes about Jinqi Ying's email should not appear in the bib note field."""
        bib_text = (ROOT / "asia.bib").read_text(encoding="utf-8")
        # These strings must NOT appear in a note = {...} field; they should be in annotation.
        forbidden_in_note = [
            "Cited by Jinqi Ying",
            "email correspondence of 2026-06-23",
            "Bibliographic details follow",
            "full publication details were not securely located online",
        ]
        import re as _re
        # Check note fields specifically
        note_fields = _re.findall(r'note\s*=\s*\{([^}]+)\}', bib_text)
        for note_content in note_fields:
            for forbidden in forbidden_in_note:
                self.assertNotIn(forbidden, note_content,
                                 msg=f"Provenance note found in note field: '{forbidden[:50]}'")

    def test_grouping_note_citation_keys_exist_in_bib(self) -> None:
        import json as _json
        import re as _re
        overrides_path = ROOT / "data/baxter_sagart/rendering_overrides.json"
        overrides = _json.loads(overrides_path.read_text(encoding="utf-8"))
        bib_text = (ROOT / "asia.bib").read_text(encoding="utf-8")

        # Check keys declared in citation_keys_used
        keys_declared = overrides.get("citation_keys_used") or []
        for key in keys_declared:
            self.assertIn(f"{{{key},", bib_text,
                          msg=f"Citation key '{key}' in citation_keys_used not found in asia.bib")

        # Also extract citation keys from rendered note strings (process through format to
        # resolve double-brace escapes), and check those against asia.bib
        all_note_keys: set[str] = set()
        for merge in (overrides.get("merges") or []):
            primary_id = merge["primary_gsc_id"]
            secondary_ids = merge.get("secondary_gsc_ids") or ["XX-XX"]
            for field in ("note", "primary_render_note", "secondary_cross_reference_note"):
                template = merge.get(field) or ""
                if not template:
                    continue
                try:
                    formatted = template.format(
                        primary_gsc_id=primary_id,
                        secondary_gsc_id=secondary_ids[0],
                    )
                except (KeyError, IndexError):
                    formatted = template
                for key in _re.findall(r"\\parencite\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}", formatted):
                    all_note_keys.update(k.strip() for k in key.split(",") if k.strip())

        for key in sorted(all_note_keys):
            self.assertIn(f"{{{key},", bib_text,
                          msg=f"Citation key '{key}' used in grouping note not found in asia.bib")

        # Also check all parencite keys in the generated TeX
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        for body in _re.findall(r"\\parencite\s*(?:\[[^\]]*\])?\s*\{([^}]+)\}", rendered):
            for key in body.split(","):
                key = key.strip()
                if key:
                    self.assertIn(f"{{{key},", bib_text,
                                  msg=f"\\parencite key '{key}' in generated TeX not found in asia.bib")

    def test_chinese_author_fields_have_no_tone_marks(self) -> None:
        """Author fields containing CJK characters must not contain tone-marked pinyin vowels.

        Per project bibliography policy: author names use pinyin without tone marks,
        followed by Chinese characters (e.g. 'Ji Xusheng 季旭昇', not 'Jì Xùshēng 季旭昇').
        """
        import re as _re
        bib_text = (ROOT / "asia.bib").read_text(encoding="utf-8")
        # Tone-marked vowels (a e i o u with combining diacritics, plus ü variants)
        tone_vowels = _re.compile(
            r'[āáǎàēéěèīíǐìōóǒòūúǔùǖǘǚǜ]',
            _re.UNICODE,
        )
        cjk_char = _re.compile(r'[\u4e00-\u9fff\u3400-\u4dbf]')
        # Extract author/editor fields from fixed entries
        fixed_keys = {'Ji2014Shuowen', 'Ying2023ZhouPhonology', 'Li1998NanyueTally',
                      'Xu2022ShangchengPi', 'He2025SpecialPhonology'}
        entries_re = _re.compile(r'@\w+\{([^,]+),(.*?)(?=\n@|\Z)', _re.DOTALL)
        for m in entries_re.finditer(bib_text):
            key = m.group(1).strip()
            if key not in fixed_keys:
                continue
            body = m.group(2)
            author_m = _re.search(r'author\s*=\s*\{([^}]+)\}', body)
            if not author_m:
                continue
            author_value = author_m.group(1)
            if cjk_char.search(author_value):
                tone_match = tone_vowels.search(author_value)
                self.assertIsNone(
                    tone_match,
                    msg=f"{key}: author field contains a tone-marked character in: {author_value!r}",
                )
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        self.assertIn("A Chinese Historical Phonology Dictionary", rendered)
        self.assertIn("Curated Schuessler Series with Old Chinese Reconstructions", rendered)
        self.assertIn(r"\section*{Introduction}", rendered)
        self.assertIn(r"\parencite{schuessler-2009}", rendered)
        self.assertIn(r"\printbibliography[heading=none]", rendered)
        self.assertIn(r"\addbibresource{asia.bib}", rendered)
        self.assertIn(r"{\Large\bfseries Semantic Component Abbreviations\par}", rendered)
        self.assertIn(r"{\Large\bfseries Schuessler Series\par}", rendered)
        self.assertNotIn(r"\section*{Curated pilot series in comparable format}", rendered)
        self.assertIn(r"\lehead{\small Chinese Historical Phonology Dictionary}", rendered)
        self.assertIn(r"\rohead{\small \rightmark}", rendered)
        self.assertIn(r"\lohead{}", rendered)
        self.assertIn(r"\rehead{}", rendered)
        self.assertIn(r"\documentclass[twoside, xetex, svgnames, 12pt]{scrartcl}", rendered)
        self.assertIn(r"\markright{01. *a}", rendered)
        self.assertIn(r"\markright{19. *oy}", rendered)
        self.assertIn(r"\markright{Introduction}", rendered)
        self.assertIn(r"\markright{Bibliography}", rendered)
        self.assertNotIn(r"\section*{\centering", rendered)
        self.assertLess(
            rendered.index(r"\section*{Introduction}"),
            rendered.index(r"{\Large\bfseries Semantic Component Abbreviations\par}"),
        )
        self.assertLess(
            rendered.index(r"{\Large\bfseries Schuessler Series\par}"),
            rendered.index(r"\printbibliography[heading=none]"),
        )
        self.assertLess(
            rendered.index(r"{\Large\bfseries Semantic Component Abbreviations\par}"),
            rendered.index(r"{\Large\bfseries Schuessler Series\par}"),
        )
        self.assertLess(rendered.index(r"{\Large\bfseries Semantic Component Abbreviations\par}"), rendered.index(r"\paragraph{\textoversetlarge{"))
        self.assertNotIn("entry aliases:", rendered)
        self.assertNotIn("(shàng)", rendered)
        self.assertNotIn("(still, yet, even, still more)", rendered)
        self.assertNotIn("(gé)", rendered)
        self.assertNotIn("(leather, to reform, to revolutionize)", rendered)
        self.assertNotIn("Chapter", rendered)
        self.assertNotIn(r"\chapter", rendered)
        self.assertNotIn("Introduction placeholder.", rendered)
        self.assertNotIn("References for this introduction", rendered)

    def test_generated_sample_rhyme_headings_are_centered_and_all_labeled(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        entries = self.load_active_entries()
        groups = render_curated_series.group_entries_by_rhyme_section(entries)
        headings = re.findall(
            r"\\begin\{center\}\s*\{\\Large\\bfseries (\d{2}\. \*[^\n]+?)\\par\}\s*\\end\{center\}",
            rendered,
        )
        self.assertEqual(len(headings), len(groups))
        self.assertIn("01. *a", headings)
        self.assertIn("17. *ek", headings)
        self.assertIn("19. *oy", headings)
        self.assertIn("30. *ut", headings)
        self.assertFalse(re.search(r"\\section\*\{\\centering \d{2}\}", rendered))
        self.assertNotIn(r"\section*{\centering", rendered)

    def test_generated_sample_preserves_labialized_codas_and_top_level_division_marks(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        block_0212 = self.extract_entry_block(rendered, "02-12")
        self.assertRegex(
            block_0212,
            re.compile(r"\{\\large\{qu(?:\\textoverset\{a\}\{o\}|o)k[₀₁₂₃₄₅₆₇₈₉]*\}\},"),
        )
        block_0334 = self.extract_entry_block(rendered, "03-34")
        self.assertIn(r"\textoverset{b}{a}", block_0334)
        self.assertRegex(
            block_0334,
            re.compile(r"\{\\large\{k\\textoverset\{b\}\{a\}ṅ[₀₁₂₃₄₅₆₇₈₉]*\}\},"),
        )

    def test_hand_done_01_01_hierarchy_snapshot(self) -> None:
        entries = json.loads((ROOT / "data/current_tex_entries.json").read_text(encoding="utf-8"))["entries"]
        entry = next(item for item in entries if item["id"] == "01-01")
        nodes = analyze_hierarchy_gap.extract_intermediate_nodes(entry["raw_block"])
        self.assertEqual(len(nodes), 5)
        for character in ["固", "胡", "居", "辜", "苦"]:
            self.assertTrue(any(character in node["character_line"] for node in nodes))

    def test_current_01_01_additions_use_inherited_hierarchy(self) -> None:
        entry = json.loads((ROOT / "data/entries/curation/01-01.json").read_text(encoding="utf-8"))
        by_character = {candidate["character"]: candidate for candidate in entry["proposed_additions"]}
        self.assertEqual(by_character["痼"]["hierarchy_assignment"]["parent_character"], "固")
        self.assertEqual(by_character["個"]["hierarchy_assignment"]["parent_character"], "固")

    def test_missing_series_additions_use_generated_hierarchy(self) -> None:
        entry_0201 = json.loads((ROOT / "data/entries/curation/02-01.json").read_text(encoding="utf-8"))
        by_character_0201 = {candidate["character"]: candidate for candidate in entry_0201["proposed_additions"]}
        self.assertEqual(by_character_0201["喀"]["hierarchy_assignment"]["parent_character"], "客")
        self.assertEqual(by_character_0201["露"]["hierarchy_assignment"]["parent_character"], "路")

        entry_3803 = json.loads((ROOT / "data/entries/curation/38-03.json").read_text(encoding="utf-8"))
        by_character_3803 = {candidate["character"]: candidate for candidate in entry_3803["proposed_additions"]}
        self.assertEqual(by_character_3803["飲"]["hierarchy_assignment"]["parent_character"], "酓")
        self.assertEqual(by_character_3803["錦"]["hierarchy_assignment"]["parent_character"], "金")

    def test_specific_hierarchy_cases_do_not_over_nest(self) -> None:
        entry_3803 = json.loads((ROOT / "data/entries/curation/38-03.json").read_text(encoding="utf-8"))
        by_character_3803 = {candidate["character"]: candidate for candidate in entry_3803["proposed_additions"]}
        self.assertEqual(by_character_3803["金"]["hierarchy_assignment"]["status"], "assigned-to-top-level")
        self.assertEqual(by_character_3803["金"]["hierarchy_assignment"]["parent_character"], "今")
        self.assertEqual(by_character_3803["㜝"]["hierarchy_assignment"]["parent_character"], "酓")

        entry_2614 = json.loads((ROOT / "data/entries/curation/26-14.json").read_text(encoding="utf-8"))
        by_character_2614 = {candidate["character"]: candidate for candidate in entry_2614["proposed_additions"]}
        self.assertIsNone(by_character_2614["眂"]["hierarchy_assignment"])
        self.assertEqual(by_character_2614["低"]["hierarchy_assignment"]["parent_character"], "氐")

        entry_1332 = json.loads((ROOT / "data/entries/curation/13-32.json").read_text(encoding="utf-8"))
        by_character_1332 = {candidate["character"]: candidate for candidate in entry_1332["proposed_additions"]}
        self.assertEqual(by_character_1332["修"]["hierarchy_assignment"]["status"], "assigned-to-top-level")
        self.assertEqual(by_character_1332["修"]["hierarchy_assignment"]["parent_character"], "攸")
        self.assertEqual(by_character_1332["䩦"]["hierarchy_assignment"]["parent_character"], "攸")

    def test_generated_sample_gathers_subseries_at_the_end_of_each_level(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")

        block_0201 = self.extract_entry_block(rendered, "02-01")
        self.assertLess(block_0201.index("格\t%"), block_0201.index(r"\begin{itemize}[noitemsep]"))
        self.assertIn(r"\item {\Large{客}}", block_0201)
        self.assertIn(r"\item {\Large{洛}}", block_0201)
        self.assertIn(r"\item {\Large{路}}", block_0201)

        block_0430 = self.extract_entry_block(rendered, "04-30")
        self.assertLess(block_0430.index("耜\t%"), block_0430.index(r"\item {\Large{以}}"))
        self.assertLess(block_0430.index("飴\t%"), block_0430.index(r"\item {\Large{枲}}"))
        self.assertLess(block_0430.index(r"\item {\Large{枲}}"), block_0430.index(r"\item {\Large{矣}}"))
        self.assertLess(block_0430.index(r"\item {\Large{矣}}"), block_0430.index(r"\item {\Large{台}}"))

        block_2805 = self.extract_entry_block(rendered, "28-05")
        self.assertLess(block_2805.index("諱\t%"), block_2805.index(r"\item {\Large{衛}}"))

        block_3240 = self.extract_entry_block(rendered, "32-40")
        self.assertLess(block_3240.index("愍\t%"), block_3240.index(r"\item {\Large{昬}}"))

        block_3521 = self.extract_entry_block(rendered, "35-21")
        self.assertLess(block_3521.index(r"\item {\Large{劫}}"), block_3521.index(r"\item {\Large{盇}}"))

        block_3803 = self.extract_entry_block(rendered, "38-03")
        self.assertLess(block_3803.index(r"\item {\Large{侌}}"), block_3803.index(r"\item {\Large{陰}}"))
        self.assertLess(block_3803.index(r"\item {\Large{酓}}"), block_3803.index(r"\item {\Large{金}}"))
        self.assertLess(block_3803.index(r"\item {\Large{金}}"), block_3803.index("錦\t%"))
        self.assertLess(block_3803.index(r"\item {\Large{欽}}"), block_3803.index("廞\t%"))

    def test_bad_subseries_roots_are_replaced_by_conservative_values(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        self.assertIn(r"\item {\Large{湯}}", rendered)
        self.assertRegex(rendered, re.compile(r"= \{\\large\{laṅ[₀₁₂₃₄₅₆₇₈₉]*\}\},"))
        self.assertIn(r"\item {\Large{台}}", rendered)
        self.assertRegex(rendered, re.compile(r"= \{\\large\{ly[₀₁₂₃₄₅₆₇₈₉]*\}\},"))
        self.assertIn(r"\item {\Large{咅}}", rendered)
        self.assertRegex(rendered, re.compile(r"= \{\\large\{py[₀₁₂₃₄₅₆₇₈₉]*\}\},"))
        self.assertIn(r"\item {\Large{星}}", rendered)
        self.assertRegex(rendered, re.compile(r"= \{\\large\{(?:seṅ|tseṅ)[₀₁₂₃₄₅₆₇₈₉]*\}\},"))
        self.assertNotIn("ɡ‧", rendered)
        self.assertNotIn(r"= {\large{khaṅ}},", rendered)
        self.assertNotIn(r"= {\large{khy}},", rendered)
        self.assertNotIn(r"= {\large{phy}},", rendered)
        self.assertNotIn(r"= {\large{theṅ}},", rendered)

    def test_14_14_uses_family_root_not_me_in_rendered_block(self) -> None:
        entry = json.loads((ROOT / "data/entries/curation/14-14.json").read_text(encoding="utf-8"))
        resolved = entry.get("resolved_series_root") or {}
        expected_display_root = resolved.get("display_root") or ""

        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")
        block = self.extract_entry_block(rendered, "14-14")
        self.assertNotIn(r"{\large{me₂}},", block)
        self.assertNotIn(r"\textsuperscript{dic·}me₂", block)
        self.assertNotIn(r"\textsuperscript{ser·}me₂", block)
        self.assertNotIn("·me₂, duwk", block)
        self.assertTrue(expected_display_root, msg="14-14 missing resolved display_root in source data")
        self.assertIn(expected_display_root, block)

    def test_07_09_and_07_22_apply_shengfu_l_to_y_roots_in_rendered_blocks(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")

        entry_0709 = json.loads((ROOT / "data/entries/curation/07-09.json").read_text(encoding="utf-8"))
        root_0709 = (entry_0709.get("resolved_series_root") or {}).get("display_root") or (
            entry_0709.get("resolved_series_root") or {}
        ).get("root")
        block_0709 = self.extract_entry_block(rendered, "07-09")
        self.assertNotIn(r"{\large{ɡu}},", block_0709)
        self.assertTrue(root_0709, msg="07-09 missing resolved root in source data")
        self.assertIn(root_0709, block_0709)

        entry_0722 = json.loads((ROOT / "data/entries/curation/07-22.json").read_text(encoding="utf-8"))
        root_0722 = (entry_0722.get("resolved_series_root") or {}).get("display_root") or (
            entry_0722.get("resolved_series_root") or {}
        ).get("root")
        block_0722 = self.extract_entry_block(rendered, "07-22")
        self.assertNotIn(r"{\large{lon}},", block_0722)
        self.assertTrue(root_0722, msg="07-22 missing resolved root in source data")
        self.assertIn(root_0722, block_0722)

    def test_06_13_does_not_render_glum_after_shengfu_l_cluster_fix(self) -> None:
        rendered = (ROOT / "build/generated_curated_series_sample.tex").read_text(encoding="utf-8")

        entry_0613 = json.loads((ROOT / "data/entries/curation/06-13.json").read_text(encoding="utf-8"))
        root_0613 = (entry_0613.get("resolved_series_root") or {}).get("display_root") or (
            entry_0613.get("resolved_series_root") or {}
        ).get("root")
        block_0613 = self.extract_entry_block(rendered, "06-13")
        self.assertNotIn(r"{\large{ɡlum}},", block_0613)
        self.assertNotIn("ɡlum₂", block_0613)
        self.assertNotIn("朕 ɡlum", block_0613)
        self.assertNotIn("灷 ɡlum", block_0613)
        self.assertTrue(root_0613, msg="06-13 missing resolved root in source data")
        self.assertIn(root_0613, block_0613)

    def test_active_curated_entries_have_no_candidate_parent_cycles(self) -> None:
        for entry in self.load_active_entries():
            cycles = build_parent_cycles(entry)
            self.assertFalse(cycles, msg=f"{entry['id']} has candidate-parent cycles: {cycles}")


def build_parent_cycles(entry: dict[str, object]) -> list[list[str]]:
    parent_map = {}
    for candidate in entry.get("proposed_additions", []):
        assignment = candidate.get("hierarchy_assignment") or {}
        if assignment.get("status") != "assigned-to-candidate-node":
            continue
        parent_character = assignment.get("parent_character")
        if parent_character and parent_character != candidate["character"]:
            parent_map[candidate["character"]] = parent_character

    cycles: list[list[str]] = []
    visited: set[str] = set()
    for start in parent_map:
        if start in visited:
            continue
        path: list[str] = []
        path_index: dict[str, int] = {}
        current = start
        while current in parent_map and current not in path_index and current not in visited:
            path_index[current] = len(path)
            path.append(current)
            current = parent_map[current]
        visited.update(path)
        if current in path_index:
            cycles.append(path[path_index[current] :])
    return cycles


if __name__ == "__main__":
    unittest.main()
