from __future__ import annotations

import json
import re
import sys
import tempfile
import unittest
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

import number_phonetic_transcriptions  # noqa: E402
import evaluate_pilot_render  # noqa: E402
import render_curated_series  # noqa: E402


class RenderCuratedSeriesTests(unittest.TestCase):
    def test_member_glosses_follow_the_exact_reading(self):
        candidate = {"character": "聞", "reading_glosses": [
            {"status": "approved", "reading": "miun", "english": "hear"},
            {"status": "approved", "reading": "miunH", "english": "renown"},
            {"status": "draft", "reading": "miun", "english": "unused"},
        ]}
        lines = [r"\textit{miun};", r"\textit{miunH};"]
        self.assertEqual(render_curated_series.apply_reading_glosses(lines, candidate),
                         [r"\textit{miun} ‘hear’;", r"\textit{miunH} ‘renown’; ".rstrip()])
        self.assertEqual(lines, [r"\textit{miun};", r"\textit{miunH};"])
        with self.assertRaises(ValueError):
            render_curated_series.apply_reading_glosses(lines[:1], candidate)
        with self.assertRaises(ValueError):
            render_curated_series.apply_reading_glosses(lines + lines[:1], candidate)

    def test_scoped_reading_addition_survives_preserved_member_tex(self):
        candidate = {"character": "教", "render_latex": "教\n{\\large{ka}}\n\\textit{kaewH};",
                     "approved_added_readings": ["kaew"]}
        rendered = "\n".join(render_curated_series.render_candidate_lines(candidate))
        self.assertIn(r"\textit{kaewH};", rendered)
        self.assertEqual(rendered.count(r"\textit{kaew};"), 1)
        self.assertEqual(render_curated_series.render_added_readings(rendered.splitlines(), candidate), rendered.splitlines())
        with self.assertRaises(ValueError):
            render_curated_series.render_added_readings(["教"], candidate)

    def test_node_omits_only_an_exactly_redundant_root_equation(self):
        candidate = {
            "character": "朕",
            "mand2mc_rows": [], "bs_gsr_rows": [],
            "render_latex": "朕\n{\\large{lym}},\n\\textit{drimX};",
            "transliteration_latex": r"{\large{lym}},",
            "resolved_node_root": {"root": "lym", "display_root": "lym"},
        }
        rendered = "\n".join(render_curated_series.render_candidate_node(candidate, {}))
        self.assertIn(r"{\large{lym}},", rendered)
        self.assertNotIn(r"= {\large{lym}},", rendered)
        candidate["render_latex"] = "朕\n{\\large{\\textsuperscript{hom·}lym}},\n\\textit{drimX};"
        candidate["transliteration_latex"] = r"{\large{\textsuperscript{hom·}lym}},"
        rendered = "\n".join(render_curated_series.render_candidate_node(candidate, {}))
        self.assertIn(r"= {\large{lym}},", rendered)

    def test_semantic_missing_glyph_uses_image_without_changing_source(self):
        item = {"graph_raw": "𣒚", "expanded_latin": "foll(is)"}
        rendered = "\n".join(render_curated_series.render_semantic_section({"items": [item]}))
        self.assertIn(r"\includegraphics[width=4mm]{U+2349A.png}", rendered)
        self.assertIn("foll(is)", rendered)
        self.assertEqual(item["graph_raw"], "𣒚")
        self.assertTrue((ROOT / "hard-character-images/U+2349A.png").is_file())

    def load_active_entries(self) -> list[dict[str, object]]:
        active_ids = set(render_curated_series.DEFAULT_IDS)
        entries = evaluate_pilot_render.load_curated_entries(ROOT / "data/entries/curation")
        return [entry for entry in entries if entry["id"] in active_ids]

    def make_missing_entry(
        self,
        entry_id: str,
        *,
        heading_character: str,
        subsection: str | None = None,
        root: str = "ka",
        display_root: str | None = None,
    ) -> dict:
        left, right = entry_id.split("-", 1)
        entry = {
            "id": entry_id,
            "packet_kind": "missing_series",
            "schuessler": {
                "rhyme_section": int(left),
                "series_number": int(right),
            },
            "coverage": {
                "rhyme_section": left,
            },
            "tex_entry": {"subsection": subsection} if subsection is not None else None,
            "resolved_series_root": {
                "root": root,
                "display_root": display_root or root,
                "character": heading_character,
                "source": "head_graph_supplement",
            },
            "proposed_additions": [],
        }
        return entry

    def test_render_curated_entry(self) -> None:
        entry = {
            "id": "02-01",
            "packet_kind": "missing_series",
            "candidate_source_strategy": "schuessler_k_tokens",
            "candidate_source_tokens": ["766"],
            "coverage": {"schuessler_k_tokens": "766", "combined_source_character_count": 37},
            "tex_entry": None,
            "proposed_additions": [{
                "character": "各",
                "mand2mc_count": 2,
                "bs_gsr_count": 1,
                "shengfu_character_count": 0,
                "transliteration_latex": r"{\large{\textsuperscript{arb·}kay}},",
                "mand2mc_rows": [{"pinyin": "ge4", "mc_nwh": "kak", "gsr": "0766a"}],
                "bs_gsr_rows": [{"pinyin": "gè", "mc_bs": "kak", "gsr": "0766a"}],
                "mand_bs_mc_disagreement": False,
            }],
        }
        rendered = render_curated_series.render_curated_entry(entry)
        self.assertIn("\\paragraph{\\textoversetlarge{02-01}{\\huge{各}}}", rendered)
        self.assertNotIn("\\begin{multicols}{2}", rendered)
        self.assertIn("\\textit{kak};", rendered)

    def test_render_missing_series_heading_uses_public_entry_root(self) -> None:
        entry = self.make_missing_entry(
            "21-10",
            heading_character="乂",
            root="ṅat",
            display_root="ṅat₂",
        )
        entry["proposed_additions"] = [
            {
                "character": "乂",
                "render_latex": "乂\t%yi4\n{\\large{ṅat₂}},\n\\textit{ṅiəyH};\t%0347a",
                "transliteration_latex": "{\\large{ṅat₂}},",
                "mc_resolution": {"display_forms": ["ṅiəyH"]},
                "mand2mc_rows": [{"pinyin": "yi4", "gsr": "0347a"}],
                "bs_gsr_rows": [],
                "hierarchy_assignment": {"status": "assigned-to-top-level", "parent_character": "乂"},
                "resolved_node_root": {"root": "ŋat", "display_root": "ŋat"},
                "semantic_assignment": {"abbreviation": None, "position": "none"},
            }
        ]

        rendered = render_curated_series.render_missing_series_entry(entry)

        self.assertIn(r"{\large{ṅat₂}},", rendered)
        self.assertNotIn(r"{\large{ŋat}},", rendered)

    def test_render_candidate_group_lines_strip_ordinals_for_ordinary_members(self) -> None:
        ordinary_candidate = {
            "character": "刈",
            "render_latex": "刈\t%yi4\n{\\large{ŋat₂}},\n\\textit{ṅiəyH};\t%0347b",
        }
        rendered_lines = render_curated_series.render_candidate_group_lines([ordinary_candidate], {})
        rendered = "\n".join(rendered_lines)

        self.assertIn(r"{\large{ṅat}},", rendered)
        self.assertNotIn("ŋat", rendered)
        self.assertNotIn("₂", rendered)

    def test_render_candidate_node_keeps_ordinals_for_subentry_headwords(self) -> None:
        parent_candidate = {
            "character": "父",
            "render_latex": "父\t%fu4\n{\\large{ŋat₂}},\n\\textit{fuH};\t%9999a",
            "mand2mc_rows": [],
            "bs_gsr_rows": [],
            "resolved_node_root": {"root": "ŋat₂", "display_root": "ŋat₂"},
        }
        rendered = "\n".join(render_curated_series.render_candidate_node(parent_candidate, {"父": []}))

        self.assertIn(r"{\large{ṅat₂}},", rendered)
        self.assertNotIn(r"= {\large{ṅat₂}},", rendered)

    def test_normalize_transliteration_surface_line_does_not_mutate_footnote_sources(self) -> None:
        line = (
            r"{\large{ŋuy₂}},\footnote{Source analysis keeps *k-ʔujʔ and raw ŋ in quotation.}"
        )
        normalized = render_curated_series.normalize_transliteration_surface_line(
            line,
            strip_member_ordinals=False,
        )
        self.assertIn(r"{\large{ṅuy₂}},", normalized)
        self.assertIn("raw ŋ in quotation", normalized)
        self.assertIn("*k-ʔujʔ", normalized)

    def test_normalize_candidate_surface_lines_preserves_mc_lines(self) -> None:
        lines = [
            r"鬼	%gui3",
            r"{\large{ŋuy₂}},",
            r"\textit{ŋiəyH};	%0569a",
        ]
        normalized = render_curated_series.normalize_candidate_surface_lines(
            lines,
            strip_member_ordinals=True,
        )
        self.assertEqual(normalized[0], lines[0])
        self.assertIn(r"{\large{ṅuy}},", normalized[1])
        self.assertEqual(normalized[2], lines[2])

    def test_render_existing_addendum_entry_does_not_repeat_heading(self) -> None:
        entry = {
            "id": "01-42",
            "packet_kind": "existing_addendum",
            "tex_entry": {
                "head": {"raw": r"\huge{余}"},
                "raw_block": "\\paragraph{\\textoversetlarge{01-42}{\\huge{余}}}\n{\\large{la}},\n\\textit{yiə};\n",
            },
            "entry_hierarchy": {"nodes": []},
            "proposed_additions": [
                {
                    "character": "敘",
                    "mand2mc_rows": [{"pinyin": "xu4", "gsr": "0082o"}],
                    "bs_gsr_rows": [],
                    "mc_resolution": {"display_forms": ["ziəX"]},
                    "transliteration_latex": r"{\large{la\textsuperscript{·fer}}},",
                    "hierarchy_assignment": {"status": "assigned-to-top-level"},
                }
            ],
        }

        rendered = render_curated_series.render_curated_entry(entry)

        self.assertEqual(rendered.count(r"\paragraph{\textoversetlarge{01-42}{\huge{余}}}"), 1)
        self.assertIn("% Proposed additions from imported sources for 01-42", rendered)
        self.assertIn("敘\t%xu4", rendered)

    def test_curated_overlay_strips_document_framing_but_keeps_inherited_list(self) -> None:
        inherited = "\n".join((
            r"\paragraph{\textoversetlarge{13-26}{\huge{周}}}",
            r"\textit{ciuw};",
            r"\begin{itemize}",
            r"\item inherited comparison",
            r"\end{itemize}",
        ))
        entry = {
            "id": "13-26",
            "packet_kind": "existing_addendum",
            "tex_entry": {"raw_block": r"\begin{document}" + "\n" + inherited + "\n" + r"\end{document}"},
            "proposed_additions": [],
            "published_series_commentary": {"status": "published", "text": "Reviewed."},
        }

        result = render_curated_series.render_curated_entry(entry)

        self.assertIn(inherited, result)
        self.assertNotIn(r"\begin{document}", result)
        self.assertNotIn(r"\end{document}", result)
        self.assertTrue(result.endswith(r"\par Reviewed."))

    def test_format_source_verified_gsc_label_requires_verification(self) -> None:
        self.assertEqual(
            render_curated_series.format_source_verified_gsc_label("27-20", "虫", True),
            r"虫~\gsclink{27-20}",
        )
        self.assertEqual(
            render_curated_series.format_source_verified_gsc_label("27-20", "虫", False),
            r"\gsclink{27-20}",
        )
        self.assertEqual(
            render_curated_series.format_source_verified_gsc_label("27-20", "", True),
            r"\gsclink{27-20}",
        )

    def test_render_markdown_to_latex_changes_with_source(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            intro_md = Path(temp_dir) / "intro.md"
            intro_md.write_text("# Intro\n\nFirst version.\n", encoding="utf-8")
            first = render_curated_series.render_markdown_to_latex(intro_md)

            intro_md.write_text("# Intro\n\nSecond version with \\parencite{foo}.\n", encoding="utf-8")
            second = render_curated_series.render_markdown_to_latex(intro_md)

            self.assertIn(r"\section*{Intro}", first)
            self.assertIn("First version.", first)
            self.assertIn("Second version", second)
            self.assertIn(r"\parencite{foo}", second)
            self.assertNotEqual(first, second)

    def test_introduction_citations_are_defined_in_asia_bib(self) -> None:
        intro_source = (ROOT / "content/introduction.md").read_text(encoding="utf-8")
        cited_keys = []
        for chunk in re.findall(r"\\(?:parencite|textcite)\{([^}]+)\}", intro_source):
            cited_keys.extend(key.strip() for key in chunk.split(",") if key.strip())
        self.assertTrue(cited_keys)

        bib_text = (ROOT / "asia.bib").read_text(encoding="utf-8")
        missing = [
            key
            for key in sorted(set(cited_keys))
            if not re.search(rf"@\w+\{{{re.escape(key)}\b", bib_text)
        ]
        self.assertFalse(missing, msg=f"Missing bibliography entries for: {', '.join(missing)}")

    def test_group_entries_by_rhyme_section_follows_schuessler_order(self) -> None:
        entries = [
            self.make_missing_entry("02-03", heading_character="乙"),
            self.make_missing_entry("01-02", heading_character="甲"),
            self.make_missing_entry("02-01", heading_character="丙"),
        ]
        groups = render_curated_series.group_entries_by_rhyme_section(entries)

        self.assertEqual([group[0] for group in groups], [1, 2])
        self.assertEqual([entry["id"] for entry in groups[0][1]], ["01-02"])
        self.assertEqual([entry["id"] for entry in groups[1][1]], ["02-01", "02-03"])

    def test_format_rhyme_section_heading_prefers_subsection_hint(self) -> None:
        heading = render_curated_series.format_rhyme_section_heading(
            1,
            [
                self.make_missing_entry("01-01", heading_character="甲", subsection="-a"),
                self.make_missing_entry("01-02", heading_character="乙", subsection="-a"),
                self.make_missing_entry("01-03", heading_character="丙", subsection="-ay"),
            ],
        )
        self.assertEqual(heading, "01. *a")
        section_two_heading = render_curated_series.format_rhyme_section_heading(
            2,
            [self.make_missing_entry("02-01", heading_character="丁")],
        )
        self.assertEqual(section_two_heading, "02. *ak")
        self.assertNotEqual(section_two_heading, "02")

    def test_final_rhyme_labels_follow_the_curated_mapping(self) -> None:
        self.assertEqual(render_curated_series.resolve_final_rhyme_label(4), "*y")
        self.assertEqual(render_curated_series.resolve_final_rhyme_label(17), "*ek")
        self.assertEqual(render_curated_series.resolve_final_rhyme_label(19), "*oy")
        self.assertEqual(render_curated_series.resolve_final_rhyme_label(30), "*ut")

    def test_render_document(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            main_tex = Path(temp_dir) / "main.tex"
            main_tex.write_text("\\documentclass{article}\n\\begin{document}\n\\end{document}\n", encoding="utf-8")
            intro_output = Path(temp_dir) / "generated_intro.tex"
            semantic_data = {
                "items": [
                    {
                        "graph_raw": "木",
                        "abbreviation": "arb",
                        "expanded_latin": "arb(or)",
                        "notes": "(only in test)",
                        "comments": ["(mù)", "(tree)"],
                        "used_abbreviation_aliases": ["arb"],
                    }
                ]
            }
            entries = [
                self.make_missing_entry("02-01", heading_character="乙"),
                self.make_missing_entry("01-01", heading_character="甲", subsection="-a"),
            ]
            doc = render_curated_series.render_document(
                entries,
                main_tex,
                semantic_data,
                ROOT / "content/introduction.md",
                intro_output,
            )
            self.assertIn(r"\item 木 \textbf{arb} arb(or) --- (only in test)", doc)
            self.assertNotIn("(mù)", doc)
            self.assertNotIn("(tree)", doc)
            self.assertNotIn("entry aliases", doc)
            self.assertIn(r"\begin{titlepage}", doc)
            self.assertIn("A Chinese Historical Phonology Dictionary", doc)
            self.assertIn("Curated Schuessler Series with Old Chinese Reconstructions", doc)
            self.assertIn(r"\section*{Introduction}", doc)
            self.assertIn(r"\parencite{schuessler-2009}", doc)
            self.assertIn(r"\parencite{hill-2015-transcription}", doc)
            self.assertIn(r"\printbibliography[heading=none]", doc)
            self.assertIn(r"\addbibresource{asia.bib}", doc)
            self.assertIn(r"{\Large\bfseries Semantic Component Abbreviations\par}", doc)
            self.assertIn(r"{\Large\bfseries Schuessler Series\par}", doc)
            self.assertIn(r"{\Large\bfseries 01. *a\par}", doc)
            self.assertIn(r"{\Large\bfseries 02. *ak\par}", doc)
            self.assertIn(r"\markright{01. *a}", doc)
            self.assertIn(r"\markright{02. *ak}", doc)
            self.assertIn(r"\markright{Introduction}", doc)
            self.assertIn(r"\markright{Bibliography}", doc)
            self.assertNotIn("Chapter", doc)
            self.assertNotIn(r"\chapter", doc)
            self.assertNotIn(r"\section*{\centering", doc)
            self.assertNotIn(r"\section*{Curated pilot series in comparable format}", doc)
            self.assertIn(r"\lehead{\small Chinese Historical Phonology Dictionary}", doc)
            self.assertIn(r"\rohead{\small \rightmark}", doc)
            self.assertIn(r"\lohead{}", doc)
            self.assertIn(r"\rehead{}", doc)
            self.assertIn(r"\documentclass[twoside]{article}", doc)
            self.assertEqual(doc.count(r"\ifodd\value{page}\else"), 4)
            self.assertEqual(doc.count(r"\begin{multicols*}{2}"), 3)
            self.assertEqual(doc.count(r"\end{multicols*}"), 3)
            self.assertEqual(intro_output.read_text(encoding="utf-8").splitlines()[0], r"\section*{Introduction}")
            self.assertRegex(
                doc,
                re.compile(
                    r"\\ifodd\\value\{page\}\\else\s+\\thispagestyle\{empty\}\s+\\null\s+\\clearpage\s+\\fi\s+\\markright\{Introduction\}\s+\\section\*\{Introduction\}",
                    re.MULTILINE,
                ),
            )
            self.assertRegex(
                doc,
                re.compile(
                    r"\\ifodd\\value\{page\}\\else\s+\\thispagestyle\{empty\}\s+\\null\s+\\clearpage\s+\\fi\s+\\begin\{center\}\s+\{\\Large\\bfseries 02\. \*ak\\par\}\s+\\end\{center\}",
                    re.MULTILINE,
                ),
            )
            self.assertLess(doc.index(r"{\Large\bfseries 01. *a\par}"), doc.index(r"{\Large\bfseries 02. *ak\par}"))
            self.assertNotRegex(doc, r"\\section\*\{\\centering \d{2}")
            self.assertLess(doc.index(r"\section*{Introduction}"), doc.index(r"{\Large\bfseries Semantic Component Abbreviations\par}"))
            self.assertLess(doc.index(r"{\Large\bfseries Schuessler Series\par}"), doc.index(r"\printbibliography[heading=none]"))
            self.assertNotIn("Introduction placeholder.", doc)
            self.assertNotIn("References for this introduction", doc)
            self.assertIn("\\end{document}", doc)

    def test_render_document_preserves_global_root_numbering_across_sections(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            main_tex = Path(temp_dir) / "main.tex"
            main_tex.write_text("\\documentclass{article}\n\\begin{document}\n\\end{document}\n", encoding="utf-8")
            entries = [
                self.make_missing_entry("01-01", heading_character="甲", root="ka"),
                self.make_missing_entry("02-01", heading_character="乙", root="ka"),
            ]
            number_phonetic_transcriptions.apply_numbering(entries)
            doc = render_curated_series.render_document(
                entries,
                main_tex,
                semantic_data=None,
            )

            self.assertRegex(
                doc,
                re.compile(r"\\paragraph\{\\textoversetlarge\{01-01\}\{\\huge\{甲\}\}\}\n\{\\large\{ka\}\},"),
            )
            self.assertRegex(
                doc,
                re.compile(r"\\paragraph\{\\textoversetlarge\{02-01\}\{\\huge\{乙\}\}\}\n\{\\large\{ka₂\}\},"),
            )

    def test_render_report_documents_rhyme_heading_policy(self) -> None:
        entries = [
            self.make_missing_entry("01-01", heading_character="甲", subsection="-a"),
            self.make_missing_entry("02-01", heading_character="乙"),
        ]
        report = render_curated_series.render_report(entries, Path("build/generated_curated_series_sample.tex"))
        self.assertIn("Sections with direct `tex_entry.subsection` hints", report)
        self.assertIn("| `01` | `01. *a` | 1 | `-a` | `tex_subsection` |", report)
        self.assertIn("| `02` | `02. *ak` | 1 | `*-ak` | `schuessler_heading_hint` |", report)

    def test_rhyme_section_heading_report_uses_curated_labels(self) -> None:
        entries = self.load_active_entries()
        report = render_curated_series.render_rhyme_section_heading_report(
            entries,
            Path("build/generated_curated_series_sample.tex"),
        )
        self.assertIn("# Rhyme-section heading evidence", report)
        self.assertIn("| `19` | `19. -ay` |", report)
        self.assertIn("`*y`", report)
        self.assertIn("`*ek`", report)
        self.assertIn("`*oy`", report)
        self.assertIn("`*ut`", report)

    def test_build_baxter_sagart_rendering_plan_uses_exactly_six_approved_overrides(self) -> None:
        entries = self.load_active_entries()
        overrides = render_curated_series.load_baxter_sagart_rendering_overrides(
            ROOT / "data/baxter_sagart/rendering_overrides.json"
        )
        plan = render_curated_series.build_baxter_sagart_rendering_plan(entries, overrides)
        self.assertEqual(len(plan["merges"]), 6)
        self.assertFalse(plan["skipped_merges"])
        expected_pairs = {
            ("04-26", ("04-29",)),
            ("05-37", ("13-74",)),
            ("15-07", ("27-20",)),
            ("30-19", ("30-20",)),
            ("23-12", ("25-13",)),
            ("13-71", ("16-36", "36-24")),
        }
        self.assertEqual(
            {
                (merge["primary_gsc_id"], tuple(merge["secondary_gsc_ids"]))
                for merge in plan["merges"]
            },
            expected_pairs,
        )
        safe_status_pairs = {
            ("04-26", ("04-29",)),
            ("05-37", ("13-74",)),
            ("15-07", ("27-20",)),
            ("30-19", ("30-20",)),
        }
        rendering_review_pairs = {
            ("23-12", ("25-13",)),
            ("13-71", ("16-36", "36-24")),
        }
        for merge in plan["merges"]:
            pair = (merge["primary_gsc_id"], tuple(merge["secondary_gsc_ids"]))
            if pair in safe_status_pairs:
                self.assertEqual(merge["status"], "provisional-safe-pilot")
            if pair in rendering_review_pairs:
                self.assertEqual(merge["status"], "provisional-rendering-review")
        crosswalk = json.loads(
            (ROOT / "data/baxter_sagart/series_crosswalk_draft.json").read_text(encoding="utf-8")
        )
        dossiers_by_group_id = {
            dossier["bs_group_id"]: dossier
            for dossier in crosswalk["migration_dossiers"]
        }
        for merge in plan["merges"]:
            dossier = dossiers_by_group_id[merge["bs_group_id"]]
            self.assertFalse(bool(dossier["merge_changes_roots"]))
            self.assertEqual(dossier["subscript_numbering_impact_estimate"], 0)
            self.assertFalse(dossier.get("component_overlap_members"))
            self.assertNotIn("split-schussler-series", dossier.get("component_actions") or [])
            if merge["bs_group_id"] in {
                "draft-bs-gsr-0961",
                "draft-bs-gsr-1062",
                "draft-bs-gsr-1009",
                "draft-bs-gsr-0503",
            }:
                self.assertEqual(dossier["recommended_action"], "safe-pilot-merge")
                self.assertEqual(dossier["safe_pilot_recommended_final_status"], "provisional-safe-pilot")
            if merge["bs_group_id"] in {"draft-bs-gsr-0167", "draft-bs-gsr-1154"}:
                self.assertEqual(dossier["recommended_action"], "note-only-for-now")
                self.assertEqual(dossier.get("safe_pilot_recommended_final_status", ""), "")

    def test_non_approved_second_batch_mergers_are_not_active_overrides(self) -> None:
        entries = self.load_active_entries()
        overrides = render_curated_series.load_baxter_sagart_rendering_overrides(
            ROOT / "data/baxter_sagart/rendering_overrides.json"
        )
        plan = render_curated_series.build_baxter_sagart_rendering_plan(entries, overrides)
        active = {
            (merge["primary_gsc_id"], tuple(sorted(merge["secondary_gsc_ids"])))
            for merge in plan["merges"]
        }
        inactive_second_batch = {
            ("16-22", ("16-33",)),
            ("16-27", ("19-22",)),
        }
        self.assertTrue(active.isdisjoint(inactive_second_batch))

    def test_render_document_applies_secondary_cross_reference_overlay(self) -> None:
        with tempfile.TemporaryDirectory() as temp_dir:
            main_tex = Path(temp_dir) / "main.tex"
            main_tex.write_text("\\documentclass{article}\n\\begin{document}\n\\end{document}\n", encoding="utf-8")
            entries = [
                self.make_missing_entry("04-26", heading_character="止", root="ty"),
                self.make_missing_entry("04-29", heading_character="止", root="ty", display_root="ty₈"),
            ]
            overrides = {
                "status": "pilot-internal",
                "description": "test override",
                "merges": [
                    {
                        "primary_gsc_id": "04-26",
                        "secondary_gsc_ids": ["04-29"],
                        "bs_group_id": "draft-bs-gsr-0961",
                        "status": "provisional-safe-pilot",
                        "root_policy": "preserve-current-roots",
                        "numbering_policy": "no-renumbering",
                        "note": "In the Baxter--Sagart grouping followed here, {secondary_gsc_id} is treated under {primary_gsc_id}.",
                        "primary_render_note": "In the Baxter--Sagart grouping followed here, {secondary_gsc_id} is treated under {primary_gsc_id}.",
                        "secondary_cross_reference_note": "Schuessler distinguishes {secondary_gsc_id} as a separate series. In the Baxter--Sagart grouping followed here, the {secondary_gsc_id} series is treated under {primary_gsc_id}. Retained as a Schuessler cross-reference.",
                    }
                ],
            }
            doc = render_curated_series.render_document(
                entries,
                main_tex,
                semantic_data=None,
                bs_rendering_overrides=overrides,
            )
            primary_block = evaluate_pilot_render.extract_entry_block(doc, "04-26") or ""
            secondary_block = evaluate_pilot_render.extract_entry_block(doc, "04-29") or ""
            self.assertIn(r"\baxtersagartnote{", primary_block)
            self.assertIn("treated together under", primary_block)
            self.assertIn("04-26", primary_block)
            self.assertIn("04-29", primary_block)
            self.assertIn("retained as a cross-reference", primary_block.lower())
            self.assertNotIn(r"\textit{Baxter--Sagart grouping.}", primary_block)
            self.assertNotIn(r"\textbf{Schuessler 04-29}", primary_block)
            self.assertNotIn(r"{\large{ty₈}},", primary_block)
            self.assertNotIn(r"\begin{itemize}[noitemsep]", primary_block)
            self.assertIn("Retained as a Schuessler cross-reference", secondary_block)
            self.assertNotIn("headed 止", secondary_block)
            self.assertIn("04-26", secondary_block)
            self.assertIn(r"\paragraph{\textbf{04-29.}}", secondary_block)
            self.assertNotIn(r"\textoversetlarge", secondary_block)
            self.assertNotIn(r"\huge{", secondary_block)
            self.assertNotIn(r"{\large{ty₈}},", secondary_block)
            self.assertNotIn(r"\begin{itemize}[noitemsep]", secondary_block)

    def test_baxter_sagart_rendering_report_lists_six_overrides(self) -> None:
        entries = self.load_active_entries()
        overrides_path = ROOT / "data/baxter_sagart/rendering_overrides.json"
        overrides = render_curated_series.load_baxter_sagart_rendering_overrides(overrides_path)
        plan = render_curated_series.build_baxter_sagart_rendering_plan(entries, overrides)
        report = render_curated_series.render_baxter_sagart_rendering_report(
            entries,
            Path("build/generated_curated_series_sample.tex"),
            overrides_path,
            bs_rendering_overrides=overrides,
            bs_rendering_plan=plan,
        )
        self.assertIn("Active rendering merges: 6", report)
        self.assertIn("Rendering model: primary analytic series + deduped secondary material + concluding grouping note.", report)
        self.assertIn("Secondary entry style: compact Schuessler cross-reference", report)
        self.assertIn("| `04-26` | `04-29` | `provisional-safe-pilot` |", report)
        self.assertIn("| `05-37` | `13-74` | `provisional-safe-pilot` |", report)
        self.assertIn("| `15-07` | `27-20` | `provisional-safe-pilot` |", report)
        self.assertIn("| `30-19` | `30-20` | `provisional-safe-pilot` |", report)
        self.assertIn("| `23-12` | `25-13` | `provisional-rendering-review` |", report)
        self.assertIn("| `13-71` | `16-36` | `provisional-rendering-review` |", report)
        self.assertIn("| `13-71` | `36-24` | `provisional-rendering-review` |", report)
        self.assertIn("compact-cross-reference", report)

    def test_baxter_sagart_dedup_audit_report_lists_active_pairs(self) -> None:
        entries = self.load_active_entries()
        overrides = render_curated_series.load_baxter_sagart_rendering_overrides(
            ROOT / "data/baxter_sagart/rendering_overrides.json"
        )
        plan = render_curated_series.build_baxter_sagart_rendering_plan(entries, overrides)
        report = render_curated_series.render_baxter_sagart_grouping_dedup_audit_report(entries, plan)
        self.assertIn("Active rendered groupings audited: 6", report)
        self.assertIn("| `30-19` | `30-20` |", report)
        self.assertIn("| `23-12` | `25-13` |", report)
        self.assertIn("| `13-71` | `16-36` |", report)
        self.assertIn("| `13-71` | `36-24` |", report)

    def test_default_ids_are_unique(self) -> None:
        self.assertEqual(len(render_curated_series.DEFAULT_IDS), len(set(render_curated_series.DEFAULT_IDS)))


if __name__ == "__main__":
    unittest.main()
