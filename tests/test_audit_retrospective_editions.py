"""Exercise the historical parser on synthetic layouts."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from audit_retrospective_editions import build_review_queue, extract_surface, graph_expression, reading_forms


class RetrospectiveSurfaceTests(unittest.TestCase):
    def test_leading_glottal_dot_is_part_of_the_literal_reading(self):
        readings, _ = reading_forms(r"\textit{・uw} ‘a surname’, \textit{khiu};")
        self.assertEqual(readings, ["・uw", "khiu"])
        self.assertEqual(reading_forms(r"\textit{{\sil{ꞏ}}uw};")[0], ["・uw"])
        self.assertEqual(reading_forms(r"\textit{u・w};")[0], [])

    def test_graph_variation_selector_and_image(self):
        self.assertEqual(graph_expression("𠀀\U000e0100"), ("𠀀\U000e0100",))
        self.assertEqual(graph_expression(r"\includegraphics[height=1em]{glyph.png}"), ("image:glyph.png",))

    def test_parser_diagnostics_can_retain_original_locators(self):
        source = r"""\gsctarget{99-01}
\begin{itemize}
\item \textbf{Editorial label}
{\large{ka}},
\textit{kaX}; % an unassigned reading
\end{itemize}"""
        rows = []
        records, diagnostics = extract_surface(source, diagnostic_rows=rows)
        self.assertFalse(records)
        self.assertEqual(list(diagnostics.values()), [1, 1, 1])
        self.assertEqual([(row["series"], row["line"]) for row in rows], [("99-01", line) for line in (3, 4, 5)])
        self.assertEqual(rows[-1]["raw"], r"\textit{kaX}; % an unassigned reading")

    def test_graph_readings_and_line_numbers_survive_nested_notes(self):
        source = r"""\gsctarget{99-01}
甲
{\large{ka}},
\textit{kaX};
\begin{itemize}
\item {\Large{乙}}
\begin{itemize}
\item 𠀀
\textit{ʔit}; ‘synthetic gloss’\footnote{丙
\textit{rejected}; {nested}}
\textit{ʔitH};
\end{itemize}
\end{itemize}"""
        records, diagnostics = extract_surface(source)
        self.assertFalse(diagnostics)
        self.assertEqual([record.graphs for record in records], [("甲",), ("乙",), ("𠀀",)])
        self.assertEqual(records[0].roots, [r"{\large{ka}},"])
        self.assertEqual(records[0].readings, ["kaX"])
        member = records[2]
        self.assertEqual(member.parent_path, (("乙",),))
        self.assertEqual(member.readings, ["ʔit", "ʔitH"])
        self.assertEqual([number for number, _ in member.evidence], [9, 11])

    def test_queue_deduplicates_archives_but_preserves_possible_image_and_series_matches(self):
        source = r"""\gsctarget{99-01}
\includegraphics[height=1em]{hard-character-images/U+7532.png}
\textit{kaX};
\gsctarget{99-02}
甲
\textit{kaX};
乙
\textit{ʔitX};
\textit{ʔitH};"""
        canonical, _ = extract_surface(source)
        first = {
            "series": "99-01", "graph": "甲", "readings": ["kaX"],
            "canonical_readings": [], "comparison": "no_parsed_canonical_readings_here",
            "path": "curation/99-01.json", "proposal_index": 0,
        }
        expanded = {
            **first, "series": "99-02", "graph": "乙", "readings": ["ʔitX"],
            "canonical_readings": ["ʔitX", "ʔitH"], "comparison": "partially_matching_reading_sets",
            "path": "curation/99-02.json", "proposal_index": 1,
        }
        hand = {
            "series": "99-02", "graphs": ["乙"], "line": 10, "readings": ["ʔitX"],
            "comparison": "same_series_graph_reading_differs",
        }
        queue = build_review_queue(
            [hand], [first, {**first, "path": "integrated/99-01.json"}, expanded], canonical,
        )
        self.assertEqual(queue["original_display_cases"][0]["canonical_candidates"][0]["line"], 7)
        missing, expanded = queue["archived_proposal_cases"]
        self.assertEqual(len(missing["sources"]), 2)
        self.assertEqual(
            [(r["kind"], r["series"], r["readings"]) for r in missing["canonical_candidates"]],
            [("codepoint_image", "99-01", ["kaX"]), ("exact", "99-02", ["kaX"])],
        )
        self.assertFalse(missing["historical_readings_retained"])
        self.assertTrue(expanded["historical_readings_retained"])

    def test_readings_continue_after_inline_glosses_but_not_prose(self):
        source = r"""\gsctarget{99-01}
甲
\textit{ka} ‘one’s share’; \textit{kaH} ‘an alternate sense’; compare \textit{ki}.
乙
\textit{ʔit};"""
        records, diagnostics = extract_surface(source)
        self.assertFalse(diagnostics)
        self.assertEqual(records[0].readings, ["ka", "kaH"])
        self.assertEqual(records[0].glosses, [source.splitlines()[2]])
        self.assertEqual(records[1].readings, ["ʔit"])

    def test_readings_survive_root_equation_split_over_several_lines(self):
        source = r"""\gsctarget{99-01}
\begin{itemize}
\item {\Large{甲}}
{\large{ka}}
=
{\large{ki}},
\textit{ki};
乙
\textit{ʔit};
\end{itemize}"""
        records, diagnostics = extract_surface(source)
        self.assertFalse(diagnostics)
        self.assertEqual(records[0].roots, [r"{\large{ka}}", "=", r"{\large{ki}},"])
        self.assertEqual(records[0].readings, ["ki"])
        self.assertEqual(records[1].parent_path, (("甲",),))
        self.assertEqual(records[1].readings, ["ʔit"])

    def test_split_item_head_and_semantic_prefix_preserve_the_reading_and_parent(self):
        source = r"""\gsctarget{99-01}
\begin{itemize}
\item
% comment between item command and graph
甲
{{\textsuperscript{hom·}}
\large{ka}},
\textit{kaX};
乙
{{\textsuperscript{dic·}}\large{ka}},
\textit{ki};
\end{itemize}"""
        records, diagnostics = extract_surface(source)
        self.assertFalse(diagnostics)
        self.assertEqual(records[0].roots, [r"{{\textsuperscript{hom·}}", r"\large{ka}},"])
        self.assertEqual(records[0].readings, ["kaX"])
        self.assertEqual(records[1].parent_path, (("甲",),))
        self.assertEqual(records[1].readings, ["ki"])
