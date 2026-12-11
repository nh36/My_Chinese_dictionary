"""Exercise the historical parser on synthetic layouts."""

import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from audit_retrospective_editions import extract_surface, graph_expression


class RetrospectiveSurfaceTests(unittest.TestCase):
    def test_graph_variation_selector_and_image(self):
        self.assertEqual(graph_expression("𠀀\U000e0100"), ("𠀀\U000e0100",))
        self.assertEqual(graph_expression(r"\includegraphics[height=1em]{glyph.png}"), ("image:glyph.png",))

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
