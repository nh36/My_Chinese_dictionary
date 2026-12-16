import json
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))

from migrate_editorial_inventory import migrate, replay


class EditorialMigrationTests(unittest.TestCase):
    def test_round_trip_distinguishes_repeated_graphs_and_queues_ambiguous_evidence(self):
        body = r"""\gsctarget{01-01}
\paragraph{\textoversetlarge{01-01}{\huge{古}}}
{\large{ka}},
\textit{kuX} ‘of old’;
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
                    {"status": "approved", "reading": "kuX", "english": "of old", "source": source}]},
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
