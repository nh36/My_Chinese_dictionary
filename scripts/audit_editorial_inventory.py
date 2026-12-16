"""Count editorial records and unresolved evidence without counting TeX lines."""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
import json
from pathlib import Path

from editorial_model import validate_inventory
from editorial_store import load_inventory


ROOT = Path(__file__).resolve().parents[1]


def audit(model: dict) -> dict:
    scopes = defaultdict(lambda: defaultdict(Counter))
    graphs = defaultdict(set)
    graph_tokens = defaultdict(set)
    graph_readings = defaultdict(set)
    sources = defaultdict(Counter)

    def count(series: str, kind: str, label: str) -> None:
        for scope in ("all", series.split("-", 1)[0]):
            scopes[scope][kind][label] += 1

    for sid, series in model["series"].items():
        count(sid, "series", series["kind"])
    for occurrence in model["occurrences"].values():
        sid = occurrence["series"]
        count(sid, "occurrences", occurrence["role"])
        for scope in ("all", sid[:2]):
            graphs[scope].add(tuple(occurrence["graph_tokens"]))
            graph_tokens[scope].update(occurrence["graph_tokens"])
    for reading in model["readings"].values():
        occurrence = model["occurrences"][reading["occurrence"]]
        sid = occurrence["series"]
        count(sid, "reading_gloss_status", reading["gloss_status"])
        count(sid, "reading_verification", reading["verification"])
        count(sid, "reading_earliest_attestation", reading["earliest_attestation"]["status"])
        for scope in ("all", sid[:2]):
            graph_readings[scope].add((tuple(occurrence["graph_tokens"]), reading["transcription"]))
    for sense in model["senses"].values():
        occurrence = model["occurrences"][model["readings"][sense["reading"]]["occurrence"]]
        count(occurrence["series"], "senses", "lexical_text")
    for attestation in model["attestations"].values():
        reading = model["readings"][attestation["reading"]]
        sid = model["occurrences"][reading["occurrence"]]["series"]
        work = attestation.get("work") or "unidentified_work"
        count(sid, "attestation_records", attestation["verification"])
        sources[work][attestation["verification"]] += 1
    for note in model["notes"].values():
        target = note["target"]
        if note["scope"] == "reading":
            target = model["readings"][target]["occurrence"]
        sid = target if note["scope"] == "series" else model["occurrences"][target]["series"]
        count(sid, "notes_by_scope", note["scope"])
        count(sid, "notes_by_disposition", note["disposition"])
        if note["kind"] in {"printed_character_footnote", "printed_series_footnote", "printed_footnote",
                            "published_series_commentary"}:
            count(sid, "apparatus", note["kind"])
        for clause in note.get("clauses", ()):
            count(sid, "reviewed_commentary_clauses", clause["kind"])
    for scope, table in scopes.items():
        table["distinct_inventory"] = {
            "graphic_token_sequences": len(graphs[scope]),
            "non_image_graph_tokens": sum(not token.startswith("image:") for token in graph_tokens[scope]),
            "image_paths": sum(token.startswith("image:") for token in graph_tokens[scope]),
            "graphic_token_sequence_reading_pairs": len(graph_readings[scope]),
        }
    return {
        "corpus": scopes.pop("all"),
        "chapters": scopes,
        "attestation_records_by_work": sources,
        "exception_counts": Counter(record["kind"] for record in model["exceptions"]),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--inventory", required=True, type=Path)
    parser.add_argument("--output", required=True, type=Path)
    args = parser.parse_args()
    model = load_inventory(args.inventory)
    registry = json.loads((ROOT / "data/editorial/lexicographical_sources.json").read_bytes())
    validate_inventory(model, registry)
    args.output.write_text(json.dumps(audit(model), ensure_ascii=False, indent=2, sort_keys=True) + "\n",
                           encoding="utf-8")


if __name__ == "__main__":
    main()
