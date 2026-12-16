import sys
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "scripts"))

from inventory_editorial_baseline import reading_candidates


class ReadingCandidateTests(unittest.TestCase):
    def test_scans_inline_and_consecutive_readings_but_not_italic_glosses(self):
        tex = r"""
\textit{preamble}
\gsctarget{01-01}
\item {\Large{古}} \textit{kuX} ‘old; also \textit{former}’; \textit{kuH};
故
{\large{ko}}, \textit{{\sil{ꞏ}}uH} ‘one’s friend’; % \textit{comment}
\par See the \textit{Guangyun}.
\footnote{An extended note
\textit{not a reading}.}
\end{spacing}
\textit{bibliography}
"""
        candidates = list(reading_candidates(tex))
        self.assertEqual([r["italic_argument"] for r in candidates],
                         ["kuX", "kuH", r"{\sil{ꞏ}}uH"])
        self.assertEqual([r["gloss"] for r in candidates],
                         [r"old; also \textit{former}", None, "one’s friend"])
        self.assertTrue(all(r["series"] == "01-01" and r["position"] == "inline"
                            for r in candidates))

    def test_records_unbalanced_or_unowned_markup_without_guessing(self):
        tex = "\\gsctarget{18-03}\n\\textit{kje\n\\textit{kie} ‘bridle’;"
        broken, safe = reading_candidates(tex)
        self.assertEqual(broken["disposition"], "unbalanced_italic")
        self.assertEqual(safe["italic_argument"], "kie")
        self.assertNotIn("graph_line", safe)

    def test_nested_single_quotes_stay_inside_the_lexical_gloss(self):
        tex = "\\gsctarget{18-09}\n\\textit{jiae} ‘a spelling of 蛇 ‘snake’’; \\textit{yae};"
        first, second = reading_candidates(tex)
        self.assertEqual(first["gloss"], "a spelling of 蛇 ‘snake’")
        self.assertEqual(second["italic_argument"], "yae")

    def test_plural_possessive_does_not_close_the_gloss(self):
        tex = "\\gsctarget{01-01}\n\\textit{ḫu} ‘subsist on others’ food; gruel’; \\textit{ku};"
        first, second = reading_candidates(tex)
        self.assertEqual(first["gloss"], "subsist on others’ food; gruel")
        self.assertEqual(second["italic_argument"], "ku")
